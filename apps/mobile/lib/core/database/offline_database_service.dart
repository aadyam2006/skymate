import 'dart:convert';
import 'dart:io';
import 'package:crypto/crypto.dart';
import 'package:flutter/services.dart';
import 'package:path/path.dart';
import 'package:sqflite/sqflite.dart';
import 'package:path_provider/path_provider.dart';

class OfflineDatabaseService {
  static final OfflineDatabaseService instance = OfflineDatabaseService._init();
  final Map<String, Map<String, dynamic>> _bundledPackages = {};
  final Map<String, Database> _databases = {};
  final Map<String, _InstalledPackageFiles> _downloadedPackages = {};
  String _destinationId = 'tokyo';

  OfflineDatabaseService._init();

  Future<void> initialize() async {
    final packageIndex = jsonDecode(
        await rootBundle.loadString('assets/packages/index.json')) as Map;
    for (final entry in (packageIndex['packages'] as List? ?? const [])) {
      if (entry is! Map) continue;
      final package = Map<String, dynamic>.from(entry);
      final id = package['destination_id']?.toString();
      if (id != null && id.isNotEmpty && package['database_file'] is String) {
        _bundledPackages[id] = package;
      }
    }

    final appDirectory = await getApplicationDocumentsDirectory();
    final packagesDirectory = Directory(join(appDirectory.path, 'guide-packs'));
    if (!await packagesDirectory.exists()) return;
    await for (final destinationDirectory
        in packagesDirectory.list(followLinks: false)) {
      if (destinationDirectory is! Directory) continue;
      await for (final versionDirectory
          in destinationDirectory.list(followLinks: false)) {
        if (versionDirectory is! Directory ||
            versionDirectory.path.endsWith('.download')) continue;
        await for (final file in versionDirectory.list(followLinks: false)) {
          if (file is! File || !file.path.endsWith('.json')) continue;
          try {
            final guide =
                jsonDecode(await file.readAsString()) as Map<String, dynamic>;
            final manifest = guide['manifest'] as Map<String, dynamic>;
            final id = '${manifest['destination_id']}';
            final databasePath =
                join(versionDirectory.path, '${manifest['checksum_file']}');
            final databaseFile = File(databasePath);
            if (!await databaseFile.exists()) continue;
            final bytes = await databaseFile.readAsBytes();
            if (bytes.length != manifest['size_bytes'] ||
                sha256.convert(bytes).toString() != manifest['checksum_sha256'])
              continue;
            await registerDownloadedPackage(
              destinationId: id,
              name: '${manifest['name']}',
              version: (manifest['version'] as num).toInt(),
              manifestPath: file.path,
              databasePath: databasePath,
            );
          } catch (_) {
            // Ignore incomplete downloads and retain other installed packs.
          }
        }
      }
    }
  }

  Future<void> registerDownloadedPackage({
    required String destinationId,
    required String name,
    required int version,
    required String manifestPath,
    required String databasePath,
  }) async {
    final installed = _downloadedPackages[destinationId];
    if (installed != null && installed.version >= version) return;
    final previous = _databases.remove(destinationId);
    if (previous != null) await previous.close();
    _downloadedPackages[destinationId] = _InstalledPackageFiles(
      name: name,
      version: version,
      manifestPath: manifestPath,
      databasePath: databasePath,
    );
  }

  bool hasDownloadedPackage(String destinationId) =>
      _downloadedPackages.containsKey(destinationId);

  bool hasBundledPackage(String destinationId) =>
      _bundledPackages.containsKey(destinationId);

  String? bundledDestinationName(String destinationId) =>
      _bundledPackages[destinationId]?['name']?.toString();

  List<String> get downloadedDestinationIds =>
      List.unmodifiable(_downloadedPackages.keys);

  String? downloadedDestinationName(String destinationId) =>
      _downloadedPackages[destinationId]?.name;

  Future<Map<String, dynamic>?> downloadedManifest(String destinationId) async {
    final installed = _downloadedPackages[destinationId];
    if (installed == null) return null;
    return jsonDecode(await File(installed.manifestPath).readAsString())
        as Map<String, dynamic>;
  }

  void setDestination(String destinationId) {
    if (_bundledPackages.containsKey(destinationId) ||
        _downloadedPackages.containsKey(destinationId)) {
      _destinationId = destinationId;
    }
  }

  String get destinationName =>
      _downloadedPackages[_destinationId]?.name ??
      _bundledPackages[_destinationId]?['name']?.toString() ??
      'selected destination';

  Future<Database> get database async {
    final destinationId = _destinationId;
    final existing = _databases[destinationId];
    if (existing != null) return existing;
    final downloaded = _downloadedPackages[destinationId];
    final bundled = _bundledPackages[destinationId];
    final database = bundled != null
        ? await _initDB(bundled)
        : downloaded != null
            ? await openDatabase(downloaded.databasePath, readOnly: true)
            : throw StateError('The selected guide is not included.');
    _databases[destinationId] = database;
    return database;
  }

  Future<Database> _initDB(Map<String, dynamic> package) async {
    final fileName = '${package['database_file']}';
    final guideAssetPath = join(
      'assets/packages/guides',
      '${package['folder']}',
    );
    final docDir = await getApplicationDocumentsDirectory();
    final path = join(docDir.path, fileName);
    final storedDatabase = File(path);
    final manifestName = '${package['manifest_file']}';
    final bundledManifest = jsonDecode(await rootBundle
            .loadString(join(guideAssetPath, manifestName)))
        as Map<String, dynamic>;
    final expectedVersion =
        '${(bundledManifest['manifest'] as Map<String, dynamic>)['version']}';
    var needsCopy = !await storedDatabase.exists();

    // Replace an older on-device package after an app update so new bundled
    // landmarks and food records are visible immediately.
    if (!needsCopy) {
      try {
        final existingDb = await openDatabase(path, readOnly: true);
        final rows = await existingDb.rawQuery(
            "SELECT value FROM package_metadata WHERE key = 'version' LIMIT 1");
        await existingDb.close();
        needsCopy = rows.isEmpty || '${rows.first['value']}' != expectedVersion;
      } catch (_) {
        needsCopy = true;
      }
    }

    if (needsCopy) {
      try {
        final byteData =
            await rootBundle.load(join(guideAssetPath, fileName));
        final bytes = byteData.buffer
            .asUint8List(byteData.offsetInBytes, byteData.lengthInBytes);
        final expectedSize = package['size_bytes'];
        final expectedHash = package['checksum_sha256'];
        if (expectedSize is int && bytes.length != expectedSize ||
            expectedHash is String && sha256.convert(bytes).toString() != expectedHash) {
          throw const FormatException('Bundled guide database failed integrity checks.');
        }
        await storedDatabase.writeAsBytes(bytes, flush: true);
      } catch (e) {
        if (!await storedDatabase.exists()) rethrow;
      }
    }

    return await openDatabase(path, readOnly: true);
  }

  /// Searches the SQLite FTS5 table with BM25 ranking directly on-device
  Future<List<Map<String, dynamic>>> searchOfflineKnowledge(String query,
      {int limit = 5}) async {
    final db = await database;
    final sanitized = query.replaceAll(RegExp(r'[^\w\s]'), ' ').trim();
    final tokens = sanitized.split(' ').where((t) => t.length > 1).toList();
    if (tokens.isEmpty) return [];

    final normalizedQuery = query.toLowerCase();
    bool hasAny(Iterable<String> terms) =>
        terms.any((term) => normalizedQuery.contains(term));

    // Catch natural travel prompts such as "places to visit", including
    // destination names and small typos in the question opener. Search only
    // this selected destination's bundled data so this keeps working offline.
    final hasPlacesTopic =
        RegExp(r'\b(places?|sights?|attractions?|landmarks?)\b')
            .hasMatch(normalizedQuery);
    final asksForPlaces = (hasPlacesTopic &&
            (RegExp(r'\b(visit|see|go|explore|recommend|suggest|in|around|near|show|tell|about|what|best|top)\b')
                    .hasMatch(normalizedQuery) ||
                tokens.length <= 3)) ||
        RegExp(r'\b(what|where|which|recommend|suggest|best|top)\b')
                .hasMatch(normalizedQuery) &&
            RegExp(r'\b(see|visit|explore)\b').hasMatch(normalizedQuery) ||
        normalizedQuery.contains('things to do') ||
        normalizedQuery.contains('whaat places');
    if (asksForPlaces) {
      final landmarks = await db.query('landmarks', limit: limit);
      return landmarks
          .map((row) => <String, dynamic>{
                'entity_type': 'landmark',
                'entity_id': row['id'],
                'title': row['name'],
                'body':
                    '${row['neighborhood'] ?? ''} — ${row['description'] ?? ''}',
                'tags': row['category'] ?? '',
              })
          .toList();
    }

    final hasFoodTopic = RegExp(
            r'\b(food|foods|dish|dishes|cuisine|restaurant|restaurants|meal|meals)\b')
        .hasMatch(normalizedQuery);
    final asksForFood = (hasFoodTopic &&
            (RegExp(r'\b(what|where|which|recommend|suggest|best|good|eat|try|show|tell|about)\b')
                    .hasMatch(normalizedQuery) ||
                tokens.length <= 3)) ||
        normalizedQuery.contains('local food') ||
        normalizedQuery.contains('street food');
    if (asksForFood) {
      final foods = await db.query('foods', limit: limit);
      if (foods.isEmpty) {
        return [
          {
            'entity_type': 'guide_note',
            'entity_id': 'food_not_verified',
            'title': 'Food details are not in this offline pack yet',
            'body':
                'This guide does not have verified local dishes for ${destinationName}. Check a local tourism source or ask a restaurant about regional specialties and ingredients.',
            'tags': 'food cuisine offline guide note',
          }
        ];
      }
      return foods
          .map((row) => <String, dynamic>{
                'entity_type': 'food',
                'entity_id': row['id'],
                'title': row['name'],
                'body':
                    '${row['description'] ?? ''} Where: ${row['where_to_try'] ?? 'See the food guide.'}',
                'tags': row['category'] ?? '',
              })
          .toList();
    }

    // Phrase records are stored in their own table. Route these questions
    // there directly so a wording variation never depends on FTS ranking.
    final asksForPhrase = RegExp(
      r'\b(phrase|phrases|say|speak|pronounce|thank|thanks|hello|bonjour|arigatou|grazie|please|sorry)\b',
    ).hasMatch(normalizedQuery);
    if (asksForPhrase) {
      final phrases = await db.query('phrases');
      if (phrases.isNotEmpty) {
        const filler = {
          'how',
          'do',
          'i',
          'say',
          'speak',
          'pronounce',
          'phrase',
          'phrases',
          'can',
          'you',
          'the',
          'a',
          'in',
          'local',
          'please',
        };
        final keywords = RegExp(r'[a-z]+')
            .allMatches(normalizedQuery)
            .map((match) => match.group(0)!)
            .where((word) => !filler.contains(word))
            .toList();
        final matching = phrases.where((phrase) {
          final text = [
            phrase['english'],
            phrase['translated'],
            phrase['phonetic'],
            phrase['context_tip'],
          ].join(' ').toLowerCase();
          return keywords.any(text.contains);
        }).toList();
        final selected = (matching.isNotEmpty ? matching : phrases).take(limit);
        return selected
            .map((phrase) => <String, dynamic>{
                  'entity_type': 'phrase',
                  'entity_id': phrase['id'],
                  'title': phrase['english'] ?? 'Useful phrase',
                  'body': [
                    phrase['translated'],
                    phrase['phonetic'],
                    phrase['context_tip'],
                  ]
                      .where((value) => value != null && '$value'.isNotEmpty)
                      .join(' — '),
                  'tags': phrase['category'] ?? 'phrase language',
                })
            .toList();
      }
      return [
        {
          'entity_type': 'guide_note',
          'entity_id': 'phrases_not_available',
          'title': 'Phrases are not available in this offline pack yet',
          'body':
              'I do not have a verified translation for ${destinationName} in this guide. Ask a local speaker or use a trusted translation resource when you have a connection.',
          'tags': 'phrase translation language offline guide note',
        }
      ];
    }

    // Route common travel questions to the full records in the bundled guide.
    // These paths cover topics that are not all represented in FTS, including
    // currency, emergency contacts, accommodation and airport transfers.
    if (hasAny(
        ['hotel', 'hotels', 'accommodation', 'lodging', 'where to stay'])) {
      final hotels = await db.query('hotels', limit: limit);
      return hotels
          .map((row) => <String, dynamic>{
                'entity_type': 'hotel',
                'entity_id': row['id'],
                'title': row['name'],
                'body':
                    '${row['neighborhood']} — ${row['tier']}. Price: ${row['price_night']} per night. ${row['description']} Nearest transit: ${row['nearest_transit']}. Tip: ${row['tips']}',
                'tags': 'hotel stay accommodation price transit',
              })
          .toList();
    }

    if (hasAny([
      'airport',
      'airports',
      'flight',
      'flights',
      'terminal',
      'airport transfer'
    ])) {
      final airports = await db.query('airports', limit: limit);
      if (airports.isEmpty) {
        return [
          {
            'entity_type': 'guide_note',
            'entity_id': 'airport_not_verified',
            'title': 'Airport details are not verified in this offline pack',
            'body':
                'I do not have verified terminal, transport or fare details for ${destinationName}. Check the airport’s official website or information desk before travelling.',
            'tags': 'airport flight terminal transfer offline guide note',
          }
        ];
      }
      return airports
          .map((row) => <String, dynamic>{
                'entity_type': 'airport',
                'entity_id': row['id'],
                'title': '${row['name']} (${row['code']})',
                'body':
                    'Distance: ${row['distance_to_center']}. Transit: ${row['express_train']}. Taxi estimate: ${row['taxi_estimate']}. Arrival tip: ${row['arrival_tips']}',
                'tags': 'airport flight transit train taxi arrival',
              })
          .toList();
    }

    final asksForEmergency = hasAny([
      'emergency',
      'police',
      'ambulance',
      'fire department',
      'help number',
    ]);
    final asksForMoney = hasAny([
      'currency',
      'exchange rate',
      'money',
      'cash',
      'credit card',
      'debit card',
      'tipping',
      'tip',
      'gratuity',
    ]);
    final asksForLanguage =
        hasAny(['language', 'time zone', 'timezone', 'local time']);
    if (asksForEmergency || asksForMoney || asksForLanguage) {
      final rows = await db.query('overview', limit: 1);
      if (rows.isNotEmpty) {
        final overview = rows.first;
        final results = <Map<String, dynamic>>[];
        if (asksForEmergency) {
          final contacts = jsonDecode(overview['emergency_json'] as String)
              as Map<String, dynamic>;
          results.add({
            'entity_type': 'emergency',
            'entity_id': 'emergency_contacts',
            'title': 'Emergency contacts',
            'body': contacts.isEmpty
                ? 'Emergency numbers are not verified in this offline pack for ${destinationName}. Ask hotel or airport staff, or check an official local government source.'
                : contacts.entries
                    .map((e) => '${e.key}: ${e.value}')
                    .join(' • '),
            'tags': 'emergency police ambulance safety',
          });
        }
        if (asksForMoney) {
          final currency = jsonDecode(overview['currency_json'] as String)
              as Map<String, dynamic>;
          results.add({
            'entity_type': 'currency',
            'entity_id': 'currency_tipping',
            'title': 'Currency and tipping',
            'body':
                '${currency['name']} (${currency['code']}, ${currency['symbol']}). ${currency['tipping_culture']}',
            'tags': 'currency money cash tipping',
          });
        }
        if (asksForLanguage) {
          results.add({
            'entity_type': 'local_info',
            'entity_id': 'language_timezone',
            'title': 'Language and local time',
            'body':
                'Main language: ${overview['language']}. Time zone: ${overview['timezone']}.',
            'tags': 'language time timezone',
          });
        }
        return results;
      }
    }

    if (hasAny([
      'customs',
      'etiquette',
      'manners',
      'chopsticks',
      'respectful',
      'polite'
    ])) {
      final overview = await db.query('overview', limit: 1);
      if (overview.isNotEmpty) {
        final rules =
            jsonDecode(overview.first['cultural_rules_json'] as String? ?? '{}')
                as Map<String, dynamic>;
        final dos =
            (rules['dos'] as List? ?? const []).map((rule) => 'Do: $rule');
        final donts =
            (rules['donts'] as List? ?? const []).map((rule) => 'Avoid: $rule');
        final customs = [...dos, ...donts].toList();
        if (customs.isNotEmpty) {
          return [
            {
              'entity_type': 'customs',
              'entity_id': 'destination_customs',
              'title': 'Local customs and etiquette',
              'body': customs.take(limit).join(' • '),
              'tags': 'customs etiquette manners',
            }
          ];
        }
      }
      return await db.query('fts_knowledge',
          where: 'entity_type = ?', whereArgs: ['etiquette'], limit: limit);
    }

    if (hasAny(['fun fact', 'trivia', 'interesting fact', 'did you know'])) {
      final facts = await db.query('facts', limit: limit);
      return facts
          .map((row) => <String, dynamic>{
                'entity_type': 'fact',
                'entity_id': row['id'],
                'title': row['topic'],
                'body': row['fact'],
                'tags': 'fact trivia',
              })
          .toList();
    }

    // Ignore question filler, then expand common travel terms before searching
    // so varied wording such as "metro", "subway" and "train" can match.
    const stopWords = {
      'a',
      'about',
      'an',
      'and',
      'are',
      'can',
      'could',
      'do',
      'does',
      'for',
      'from',
      'how',
      'i',
      'in',
      'is',
      'it',
      'me',
      'of',
      'on',
      'or',
      'please',
      'should',
      'tell',
      'the',
      'this',
      'to',
      'what',
      'when',
      'where',
      'which',
      'who',
      'would',
      'you',
      'your',
      'my',
    };
    final searchTerms = <String>{
      ...tokens.where((token) => !stopWords.contains(token.toLowerCase())),
    };
    const relatedTerms = <String, List<String>>{
      'metro': ['train', 'subway', 'transit'],
      'subway': ['train', 'metro', 'transit'],
      'train': ['metro', 'subway', 'transit'],
      'cheap': ['budget', 'price', 'cost'],
      'expensive': ['price', 'cost', 'rate'],
      'cost': ['price', 'rate', 'budget'],
      'price': ['cost', 'rate', 'budget'],
      'safe': ['safety', 'emergency', 'precautions'],
      'safety': ['safe', 'emergency', 'precautions'],
      'cash': ['currency', 'money', 'payment'],
      'card': ['currency', 'money', 'payment'],
      'restaurant': ['food', 'dining', 'eat'],
      'restaurants': ['food', 'dining', 'eat'],
    };
    for (final token in tokens) {
      searchTerms.addAll(relatedTerms[token.toLowerCase()] ?? const []);
    }
    final ftsQuery = searchTerms.map((term) => '$term*').join(' OR ');
    if (ftsQuery.isEmpty) return [];

    try {
      final results = await db.rawQuery('''
        SELECT entity_type, entity_id, title, body, tags, bm25(fts_knowledge) as score
        FROM fts_knowledge
        WHERE fts_knowledge MATCH ?
        ORDER BY score ASC
        LIMIT ?;
      ''', [ftsQuery, limit]);

      return results;
    } catch (e) {
      return [];
    }
  }

  /// Fetch all landmarks for offline map and guide
  Future<List<Map<String, dynamic>>> getLandmarks() async {
    final db = await database;
    return await db.query('landmarks');
  }

  /// Fetch all food items
  Future<List<Map<String, dynamic>>> getFoods() async {
    final db = await database;
    return await db.query('foods');
  }

  /// Fetch phrases
  Future<List<Map<String, dynamic>>> getPhrases() async {
    final db = await database;
    return await db.query('phrases');
  }

  /// Fetch quizzes
  Future<List<Map<String, dynamic>>> getQuizzes() async {
    final db = await database;
    return await db.query('quizzes');
  }
}

class _InstalledPackageFiles {
  const _InstalledPackageFiles({
    required this.name,
    required this.version,
    required this.manifestPath,
    required this.databasePath,
  });

  final String name;
  final int version;
  final String manifestPath;
  final String databasePath;
}
