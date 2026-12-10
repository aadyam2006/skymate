import 'dart:convert';
import 'dart:io';

import 'package:crypto/crypto.dart';
import 'package:flutter/services.dart';
import 'package:http/http.dart' as http;
import 'package:path/path.dart' as path;
import 'package:path_provider/path_provider.dart';

class DownloadedGuidePackage {
  const DownloadedGuidePackage({
    required this.destinationId,
    required this.manifestPath,
    required this.databasePath,
    required this.manifest,
  });

  final String destinationId;
  final String manifestPath;
  final String databasePath;
  final Map<String, dynamic> manifest;
}

/// Resolves small guide metadata separately from the larger, optional guide
/// databases and photos. Downloads are SHA-256 checked before installation.
class GuidePackageService {
  GuidePackageService._();

  static final instance = GuidePackageService._();
  static const _rawRepository =
      'https://raw.githubusercontent.com/aadyam2006/skymate/main';

  List<Map<String, dynamic>>? _publishedPackages;

  Future<List<Map<String, dynamic>>> publishedPackages(
      {bool refresh = false}) async {
    if (_publishedPackages == null) {
      try {
        final bundled = await rootBundle
            .loadString('assets/packages/index.json')
            .timeout(const Duration(seconds: 3));
        _publishedPackages = _readPackageIndex(bundled);
      } catch (_) {
        _publishedPackages = [];
      }
    }
    // The bundled catalog is authoritative for this installation. Refreshing
    // from the repository could expose packages that are not inside this APK.
    return List.unmodifiable(_publishedPackages ?? const []);
  }

  Future<Map<String, dynamic>?> bundledPackage(String destinationId) async {
    final packages = await publishedPackages();
    for (final package in packages) {
      if (package['destination_id'] == destinationId) return package;
    }
    return null;
  }

  Future<Map<String, dynamic>?> bundledManifest(String destinationId) async {
    final package = await bundledPackage(destinationId);
    if (package == null) return null;
    final assetPath = path.posix.join(
      'assets/packages/guides',
      '${package['folder']}',
      '${package['manifest_file']}',
    );
    return jsonDecode(await rootBundle.loadString(assetPath))
        as Map<String, dynamic>;
  }

  List<Map<String, dynamic>> _readPackageIndex(String source) {
    final index = jsonDecode(source) as Map<String, dynamic>;
    return (index['packages'] as List<dynamic>? ?? const [])
        .whereType<Map>()
        .map((entry) => Map<String, dynamic>.from(entry))
        .toList();
  }

  Future<DownloadedGuidePackage> download(Map<String, dynamic> package) async {
    final folder = '${package['folder']}';
    final manifestFile = '${package['manifest_file']}';
    final expectedId = '${package['destination_id']}';
    if (!RegExp(r'^[a-z0-9_-]+$').hasMatch(folder) ||
        path.basename(manifestFile) != manifestFile ||
        !RegExp(r'^[a-z0-9_-]+$').hasMatch(expectedId)) {
      throw const FormatException('Invalid guide package path or ID.');
    }
    final packageRoot = 'shared/packages/$folder';
    final manifestResponse = await http
        .get(_repositoryUri('$packageRoot/$manifestFile'))
        .timeout(const Duration(seconds: 20));
    if (manifestResponse.statusCode != 200) {
      throw HttpException('Could not download the guide manifest.');
    }
    final guide = jsonDecode(manifestResponse.body) as Map<String, dynamic>;
    final manifest = Map<String, dynamic>.from(guide['manifest'] as Map);
    if (manifest['destination_id'] != expectedId) {
      throw const FormatException('Guide ID does not match the catalog.');
    }

    final databaseName = '${manifest['checksum_file']}';
    final expectedHash = '${manifest['checksum_sha256']}';
    final expectedSize = manifest['size_bytes'];
    if (path.basename(databaseName) != databaseName ||
        !RegExp(r'^[a-f0-9]{64}$').hasMatch(expectedHash) ||
        expectedSize is! int ||
        expectedSize <= 0) {
      throw const FormatException('The guide manifest is incomplete.');
    }
    final databaseResponse = await http
        .get(_repositoryUri('$packageRoot/$databaseName'))
        .timeout(const Duration(seconds: 45));
    if (databaseResponse.statusCode != 200) {
      throw HttpException('Could not download the offline database.');
    }
    final databaseBytes = databaseResponse.bodyBytes;
    final actualHash = sha256.convert(databaseBytes).toString();
    if (databaseBytes.length != expectedSize || actualHash != expectedHash) {
      throw const FormatException(
          'The downloaded guide failed its size or SHA-256 check.');
    }

    final appDirectory = await getApplicationDocumentsDirectory();
    final packageDirectory = Directory(path.join(
      appDirectory.path,
      'guide-packs',
      expectedId,
      'v${manifest['version']}',
    ));
    final stagingDirectory = Directory('${packageDirectory.path}.download');
    if (await stagingDirectory.exists()) {
      await stagingDirectory.delete(recursive: true);
    }
    await stagingDirectory.create(recursive: true);
    final localDatabase = File(path.join(stagingDirectory.path, databaseName));
    await localDatabase.writeAsBytes(databaseBytes, flush: true);

    final imagePaths = <String, String>{};
    final imageAssets = (package['image_assets'] as List<dynamic>? ?? const [])
        .whereType<Map>()
        .map((asset) => Map<String, dynamic>.from(asset));
    for (final asset in imageAssets) {
      final assetPath = '${asset['asset_path']}';
      final repositoryPath = '${asset['repository_path']}';
      if (repositoryPath.contains('..') ||
          !(repositoryPath.startsWith('apps/mobile/') ||
              repositoryPath.startsWith('shared/packages/'))) {
        throw const FormatException('Invalid guide photo path.');
      }
      final imageResponse = await http
          .get(_repositoryUri(repositoryPath))
          .timeout(const Duration(seconds: 25));
      if (imageResponse.statusCode != 200) {
        throw HttpException('Could not download guide photo: $assetPath');
      }
      final imageBytes = imageResponse.bodyBytes;
      if (imageBytes.length != asset['size_bytes'] ||
          sha256.convert(imageBytes).toString() != asset['checksum_sha256']) {
        throw FormatException('Guide photo failed integrity check: $assetPath');
      }
      final localImage = File(
          path.join(stagingDirectory.path, 'images', path.basename(assetPath)));
      await localImage.parent.create(recursive: true);
      await localImage.writeAsBytes(imageBytes, flush: true);
      imagePaths[assetPath] = localImage.path;
    }

    for (final section in ['landmarks', 'foods']) {
      for (final item in (guide[section] as List<dynamic>? ?? const [])) {
        if (item is Map && item['image_asset'] is String) {
          item['image_asset'] = imagePaths[item['image_asset']];
        }
      }
    }
    final localManifest = File(path.join(stagingDirectory.path, manifestFile));
    await localManifest.writeAsString(
        const JsonEncoder.withIndent('  ').convert(guide),
        flush: true);

    if (await packageDirectory.exists()) {
      await packageDirectory.delete(recursive: true);
    }
    await packageDirectory.parent.create(recursive: true);
    await stagingDirectory.rename(packageDirectory.path);

    return DownloadedGuidePackage(
      destinationId: expectedId,
      manifestPath: path.join(packageDirectory.path, manifestFile),
      databasePath: path.join(packageDirectory.path, databaseName),
      manifest: guide,
    );
  }

  Uri _repositoryUri(String relativePath) {
    if (relativePath.startsWith('/') || relativePath.contains('..')) {
      throw const FormatException('Invalid repository asset path.');
    }
    final encodedPath =
        relativePath.split('/').map(Uri.encodeComponent).join('/');
    return Uri.parse('$_rawRepository/').resolve(encodedPath);
  }
}
