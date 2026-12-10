import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:ui';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'core/database/offline_database_service.dart';
import 'core/packages/guide_package_service.dart';
import 'core/sync/sync_queue_manager.dart';

class LiquidGlassSurface extends StatelessWidget {
  const LiquidGlassSurface({
    super.key,
    required this.child,
    this.margin = EdgeInsets.zero,
    this.padding = EdgeInsets.zero,
    this.radius = 18,
    this.fill = const Color(0xAA14261C),
  });

  final Widget child;
  final EdgeInsetsGeometry margin;
  final EdgeInsetsGeometry padding;
  final double radius;
  final Color fill;

  @override
  Widget build(BuildContext context) => ClipRRect(
        borderRadius: BorderRadius.circular(radius),
        child: BackdropFilter(
          filter: ImageFilter.blur(sigmaX: 18, sigmaY: 18),
          child: Container(
            margin: margin,
            padding: padding,
            decoration: BoxDecoration(
              color: fill,
              gradient: LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [Colors.white.withOpacity(.105), fill.withOpacity(.84)],
              ),
              borderRadius: BorderRadius.circular(radius),
              border: Border.all(color: Colors.white.withOpacity(.16)),
              boxShadow: const [
                BoxShadow(
                    color: Color(0x33000000),
                    blurRadius: 22,
                    offset: Offset(0, 10)),
              ],
            ),
            child: child,
          ),
        ),
      );
}

class SkyMateCompassMark extends StatelessWidget {
  const SkyMateCompassMark({super.key, this.size = 30});
  final double size;
  @override
  Widget build(BuildContext context) => SizedBox(
      width: size,
      height: size,
      child: CustomPaint(painter: _SkyMateCompassPainter()));
}

class _SkyMateCompassPainter extends CustomPainter {
  @override
  void paint(Canvas canvas, Size size) {
    final scale = size.shortestSide;
    Offset point(double x, double y) => Offset(size.width * x, size.height * y);
    final bg = Paint()..color = const Color(0xFF18231D);
    canvas.drawRRect(
        RRect.fromRectAndRadius(
            Offset.zero & size, Radius.circular(scale * .23)),
        bg);
    canvas.drawRRect(
        RRect.fromRectAndRadius(
            Offset.zero & size, Radius.circular(scale * .23)),
        Paint()
          ..color = const Color(0xFF314338)
          ..style = PaintingStyle.stroke
          ..strokeWidth = scale * .035);
    final center = point(.5, .5);
    canvas.drawCircle(
        center,
        scale * .31,
        Paint()
          ..color = const Color(0xFF314338)
          ..style = PaintingStyle.stroke
          ..strokeWidth = scale * .045);
    canvas.drawCircle(
        center,
        scale * .27,
        Paint()
          ..color = const Color(0xFF83D7A2)
          ..style = PaintingStyle.stroke
          ..strokeWidth = scale * .025);
    final tick = Paint()
      ..color = const Color(0xFFB6E8C8)
      ..strokeWidth = scale * .035
      ..strokeCap = StrokeCap.round;
    for (final pair in [
      [point(.5, .12), point(.5, .20)],
      [point(.5, .80), point(.5, .88)],
      [point(.12, .5), point(.20, .5)],
      [point(.80, .5), point(.88, .5)]
    ]) {
      canvas.drawLine(pair[0], pair[1], tick);
    }
    final route = Paint()..color = const Color(0xFF83D7A2);
    for (var i = 0; i < 5; i++) {
      final t = i / 5;
      final x = .30 + (.67 - .30) * t;
      final y = .70 + (.45 - .70) * t - .09 * 4 * t * (1 - t);
      canvas.drawCircle(point(x, y), scale * .025, route);
    }
    canvas.drawCircle(point(.30, .70), scale * .045, route);
    final plane = Path()
      ..moveTo(size.width * .82, size.height * .24)
      ..lineTo(size.width * .77, size.height * .34)
      ..lineTo(size.width * .58, size.height * .52)
      ..lineTo(size.width * .55, size.height * .48)
      ..close();
    canvas.drawPath(plane, Paint()..color = const Color(0xFFA8B981));
    canvas.drawLine(
        point(.82, .24),
        point(.72, .29),
        Paint()
          ..color = const Color(0xFFE0F2FE)
          ..strokeWidth = scale * .012
          ..strokeCap = StrokeCap.round);
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => false;
}

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await SyncQueueManager.instance.initialize();
  await OfflineDatabaseService.instance.initialize();
  unawaited(GuidePackageService.instance.publishedPackages(refresh: true));
  runApp(const SkyMateApp());
}

class SkyMateApp extends StatelessWidget {
  const SkyMateApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'SkyMate',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        brightness: Brightness.dark,
        scaffoldBackgroundColor: const Color(0xFF0A1510),
        primaryColor: const Color(0xFF407A56),
        colorScheme: const ColorScheme.dark(
          primary: Color(0xFF83D7A2),
          secondary: Color(0xFFB6E8C8),
          surface: Color(0xCC14261C),
        ),
      ),
      home: const MainNavigationShell(),
    );
  }
}

class MainNavigationShell extends StatefulWidget {
  const MainNavigationShell({super.key});

  @override
  State<MainNavigationShell> createState() => _MainNavigationShellState();
}

class _MainNavigationShellState extends State<MainNavigationShell> {
  int _currentIndex = 0;
  bool _isInFlightMode = true;
  String _destinationId = 'tokyo';

  List<Widget> _buildScreens() => [
        ExploreScreen(
          destinationId: _destinationId,
          onDestinationChanged: (id) => setState(() => _destinationId = id),
        ),
        AICopilotScreen(key: ValueKey('ai-$_destinationId')),
        PhrasesScreen(key: ValueKey('phrases-$_destinationId')),
        QuizScreen(key: ValueKey('quiz-$_destinationId')),
      ];

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        backgroundColor: const Color(0xCC0C1912),
        elevation: 0,
        title: Row(
          children: [
            const SkyMateCompassMark(),
            const SizedBox(width: 10),
            const Text(
              'SkyMate',
              style: TextStyle(
                  fontWeight: FontWeight.bold,
                  fontSize: 18,
                  color: Colors.white),
            ),
            const SizedBox(width: 8),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
              decoration: BoxDecoration(
                color: const Color(0xFF10B981).withOpacity(0.15),
                borderRadius: BorderRadius.circular(12),
                border:
                    Border.all(color: const Color(0xFF10B981).withOpacity(0.3)),
              ),
              child: const Text(
                'Offline',
                style: TextStyle(
                    fontSize: 11,
                    color: Color(0xFF34D399),
                    fontWeight: FontWeight.w600),
              ),
            ),
          ],
        ),
        actions: [
          IconButton(
            icon: Icon(
              _isInFlightMode
                  ? Icons.airplanemode_active
                  : Icons.airplanemode_inactive,
              color: _isInFlightMode ? const Color(0xFF83D7A2) : Colors.grey,
            ),
            tooltip: 'Toggle In-Flight Mode',
            onPressed: () async {
              setState(() {
                _isInFlightMode = !_isInFlightMode;
              });
              if (!_isInFlightMode) {
                final queue = SyncQueueManager.instance;
                final pendingCount = queue.pendingEventsCount;
                final synced =
                    pendingCount > 0 ? await queue.flushQueue() : false;
                if (!context.mounted) return;
                final sentCount = pendingCount - queue.pendingEventsCount;
                ScaffoldMessenger.of(context).showSnackBar(
                  SnackBar(
                    content: Text(pendingCount == 0
                        ? 'Flight mode is off. Offline guides are still available.'
                        : synced
                            ? 'Synced $sentCount queued event${sentCount == 1 ? '' : 's'}.'
                            : 'Could not sync all events. ${queue.pendingEventsCount} remain saved offline.'),
                  ),
                );
              }
            },
          ),
        ],
      ),
      body: Stack(
        children: [
          const Positioned.fill(
            child: DecoratedBox(
              decoration: BoxDecoration(
                gradient: RadialGradient(
                  center: Alignment(-.85, -.9),
                  radius: 1.35,
                  colors: [Color(0xFF193D2B), Color(0xFF0A1510)],
                ),
              ),
            ),
          ),
          IndexedStack(index: _currentIndex, children: _buildScreens()),
        ],
      ),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _currentIndex,
        onDestinationSelected: (idx) => setState(() => _currentIndex = idx),
        backgroundColor: const Color(0xCC0C1912),
        indicatorColor: const Color(0xFF4BA575).withOpacity(0.32),
        destinations: const [
          NavigationDestination(
              icon: Icon(Icons.explore_outlined),
              selectedIcon: Icon(Icons.explore, color: Color(0xFF83D7A2)),
              label: 'Explore'),
          NavigationDestination(
              icon: Icon(Icons.auto_awesome_outlined),
              selectedIcon: Icon(Icons.auto_awesome, color: Color(0xFF83D7A2)),
              label: 'AI Copilot'),
          NavigationDestination(
              icon: Icon(Icons.translate_outlined),
              selectedIcon: Icon(Icons.translate, color: Color(0xFF83D7A2)),
              label: 'Phrases'),
          NavigationDestination(
              icon: Icon(Icons.quiz_outlined),
              selectedIcon: Icon(Icons.quiz, color: Color(0xFF83D7A2)),
              label: 'Quiz'),
        ],
      ),
    );
  }
}

// 1. EXPLORE SCREEN
class ExploreScreen extends StatefulWidget {
  const ExploreScreen(
      {super.key,
      required this.destinationId,
      required this.onDestinationChanged});

  final String destinationId;
  final ValueChanged<String> onDestinationChanged;

  @override
  State<ExploreScreen> createState() => _ExploreScreenState();
}

class _ExploreScreenState extends State<ExploreScreen> {
  static const _destinations = <String, String>{
    'tokyo': 'tokyo_jp_v1.json',
    'paris': 'paris_fr_v1.json',
    'nyc': 'nyc_us_v1.json',
    'bali': 'bali_id_v1.json',
    'rome': 'rome_it_v1.json',
    'dubai': 'dubai_ae_v1.json',
    'goa': 'goa_in_v1.json',
    'london': 'london_uk_v1.json',
  };

  late String _destinationId;
  late Future<Map<String, dynamic>> _guide;
  late Future<List<Map<String, dynamic>>> _catalog;

  @override
  void initState() {
    super.initState();
    _destinationId = widget.destinationId;
    _guide = _loadGuide(_destinationId);
    _catalog = _loadCatalog();
  }

  @override
  void didUpdateWidget(covariant ExploreScreen oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.destinationId != widget.destinationId) {
      _destinationId = widget.destinationId;
      _guide = _loadGuide(_destinationId);
    }
  }

  Future<Map<String, dynamic>> _loadGuide(String id) async {
    final downloaded =
        await OfflineDatabaseService.instance.downloadedManifest(id);
    if (downloaded != null) return downloaded;
    final file = _destinations[id];
    if (file == null) throw StateError('This guide is not installed.');
    final source = await rootBundle.loadString('assets/packages/$file');
    return jsonDecode(source) as Map<String, dynamic>;
  }

  Future<List<Map<String, dynamic>>> _loadCatalog() async {
    final source =
        await rootBundle.loadString('assets/destination_catalog.json');
    final catalog = jsonDecode(source) as Map<String, dynamic>;
    final countryAliases =
        (catalog['country_aliases'] as Map<String, dynamic>? ?? {});
    final regionAliases =
        (catalog['india_region_aliases'] as Map<String, dynamic>? ?? {});
    final publishedPackages = [
      ...await GuidePackageService.instance.publishedPackages(),
    ];
    for (final id in OfflineDatabaseService.instance.downloadedDestinationIds) {
      final guide =
          await OfflineDatabaseService.instance.downloadedManifest(id);
      final manifest = guide?['manifest'];
      if (manifest is Map<String, dynamic> &&
          !publishedPackages
              .any((package) => package['destination_id'] == id)) {
        publishedPackages.add({
          'destination_id': id,
          'name': manifest['name'],
          'country': manifest['country'],
          'installed': true,
        });
      }
    }
    Map<String, dynamic>? packageForId(String? id) {
      if (id == null) return null;
      for (final package in publishedPackages) {
        if (package['destination_id'] == id) return package;
      }
      return null;
    }

    Map<String, dynamic>? packageForCountry(String name) {
      for (final package in publishedPackages) {
        if (package['coverage_scope'] == 'country' &&
            '${package['country']}'.toLowerCase() == name.toLowerCase()) {
          return package;
        }
      }
      return null;
    }

    final entries = <Map<String, dynamic>>[];
    for (final name in (catalog['countries'] as List<dynamic>).cast<String>()) {
      final package = packageForCountry(name);
      entries.add({
        'name': name,
        'kind': 'Country',
        'country': name,
        'aliases': countryAliases[name] ?? const <String>[],
        'guide_id': package?['destination_id'],
        'package': package,
      });
    }
    for (final region in (catalog['india_regions'] as List<dynamic>)
        .cast<Map<String, dynamic>>()) {
      final mappedId = region['guide_id'] as String?;
      Map<String, dynamic>? package = packageForId(mappedId);
      String? guideId = mappedId;
      if (package == null) {
        for (final candidate in publishedPackages) {
          final sameCountry =
              '${candidate['country']}'.toLowerCase() == 'india';
          final sameRegion = '${candidate['name']}'.toLowerCase() ==
                  '${region['name']}'.toLowerCase() ||
              '${candidate['region']}'.toLowerCase() ==
                  '${region['name']}'.toLowerCase() ||
              '${candidate['destination_id']}'.toLowerCase() ==
                  '${region['name']}'.toLowerCase().replaceAll(' ', '_');
          if (sameCountry && sameRegion) {
            package = candidate;
            guideId = '${candidate['destination_id']}';
            break;
          }
        }
      }
      entries.add({
        'name': region['name'],
        'kind': region['type'] == 'state'
            ? 'Indian state'
            : 'Indian union territory',
        'country': 'India',
        'aliases': regionAliases[region['name']] ?? const <String>[],
        'guide_id': guideId,
        'package': package,
      });
    }
    final catalogCityIds = <String>{};
    for (final city
        in (catalog['cities'] as List<dynamic>).cast<Map<String, dynamic>>()) {
      final cityId = city['guide_id'] as String?;
      final package = packageForId(cityId);
      if (cityId != null) catalogCityIds.add(cityId);
      entries.add({
        'name': city['name'],
        'kind': 'City guide',
        'country': city['country'],
        'guide_id': package?['destination_id'] ?? cityId,
        'package': package,
      });
    }
    for (final package in publishedPackages) {
      final id = '${package['destination_id']}';
      if (catalogCityIds.contains(id)) continue;
      entries.add({
        'name': package['name'],
        'kind': 'City guide',
        'country': package['country'],
        'aliases': const <String>[],
        'guide_id': id,
        'package': package,
      });
    }

    final localGuideIds = <String>{
      ..._destinations.keys,
      ...OfflineDatabaseService.instance.downloadedDestinationIds,
    };
    for (final guideId in localGuideIds) {
      Map<String, dynamic>? guide =
          await OfflineDatabaseService.instance.downloadedManifest(guideId);
      if (guide == null) {
        final file = _destinations[guideId];
        if (file == null) continue;
        try {
          guide =
              jsonDecode(await rootBundle.loadString('assets/packages/$file'));
        } catch (_) {
          continue;
        }
      }
      final loadedGuide = guide;
      if (loadedGuide == null) continue;
      final manifest = loadedGuide['manifest'] as Map<String, dynamic>? ?? {};
      final place = '${manifest['name'] ?? guideId}';
      final country = '${manifest['country'] ?? ''}';
      final package = packageForId(guideId);
      final contentSections = <(String, String, String)>[
        ('landmarks', 'Place', 'explore'),
        ('foods', 'Food', 'explore'),
        ('phrases', 'Phrase', 'phrases'),
        ('facts', 'Fact', 'ai'),
        ('hotels', 'Stay', 'explore'),
        ('airports', 'Airport', 'explore'),
      ];
      for (final (section, kind, _) in contentSections) {
        for (final item
            in (loadedGuide[section] as List<dynamic>? ?? const [])) {
          if (item is! Map) continue;
          final values = item.values.whereType<String>().join(' ');
          final tips = item['tips'] is List
              ? (item['tips'] as List).join(' ')
              : '${item['tips'] ?? ''}';
          final answer = kind == 'Place'
              ? [item['description'], tips].whereType<String>().join('\n\n')
              : kind == 'Food'
                  ? [
                      item['description'],
                      item['dietary_notes'],
                      item['where_to_try']
                    ].whereType<String>().join('\n\n')
                  : kind == 'Phrase'
                      ? [
                          item['english'],
                          item['translated'],
                          item['phonetic'],
                          item['context_tip']
                        ].whereType<String>().join('\n')
                      : values;
          entries.add({
            'name': '${item['name'] ?? item['english'] ?? kind}',
            'kind': kind,
            'country': '$place, $country',
            'aliases': [item['local_name'], item['translated']]
                .whereType<String>()
                .join(' '),
            'search_text': values,
            'content_text': answer,
            'guide_id': guideId,
            'package': package,
          });
        }
      }
      for (final quiz
          in (loadedGuide['quizzes'] as List<dynamic>? ?? const [])) {
        if (quiz is! Map) continue;
        final questions = quiz['questions'] as List<dynamic>? ?? const [];
        for (final question in questions) {
          if (question is! Map) continue;
          entries.add({
            'name': question['question'] ?? 'Quiz question',
            'kind': 'Quiz',
            'country': '$place, $country',
            'aliases': '',
            'search_text': [
              question['question'],
              question['explanation'],
              ...(question['options'] as List<dynamic>? ?? const []),
            ].whereType<String>().join(' '),
            'content_text': [
              question['question'],
              (question['options'] as List<dynamic>? ?? const []).join(' · '),
              question['explanation'],
            ].whereType<String>().join('\n\n'),
            'guide_id': guideId,
            'package': package,
          });
        }
      }
    }
    for (final entry in entries) {
      final guideId = entry['guide_id'] as String?;
      final package = entry['package'];
      if (guideId == null ||
          package is! Map ||
          !OfflineDatabaseService.instance.hasDownloadedPackage(guideId)) {
        continue;
      }
      final localGuide =
          await OfflineDatabaseService.instance.downloadedManifest(guideId);
      final localManifest = localGuide?['manifest'];
      final availableVersion = package['version'];
      final installedVersion =
          localManifest is Map ? localManifest['version'] : null;
      if (availableVersion is num && installedVersion is num) {
        entry['needs_update'] = availableVersion > installedVersion;
        entry['installed_version'] = installedVersion.toInt();
        entry['available_version'] = availableVersion.toInt();
      }
    }
    return entries;
  }

  Future<void> _openDestinationSearch() async {
    _catalog = _loadCatalog();
    final entries = await _catalog;
    if (!mounted) return;
    final controller = TextEditingController();
    await showDialog<void>(
      context: context,
      builder: (dialogContext) => StatefulBuilder(
        builder: (context, setDialogState) {
          final query = controller.text.trim().toLowerCase();
          final results = entries
              .where((entry) =>
                  query.isEmpty ||
                  '${entry['name']} ${entry['aliases']} ${entry['search_text'] ?? ''} ${entry['country']} ${entry['kind']}'
                      .toLowerCase()
                      .contains(query))
              .take(40)
              .toList();
          return AlertDialog(
            backgroundColor: const Color(0xFF13231A),
            title: const Text('Find a country or place'),
            content: SizedBox(
              width: double.maxFinite,
              height: 460,
              child: Column(
                children: [
                  TextField(
                    controller: controller,
                    autofocus: true,
                    onChanged: (_) => setDialogState(() {}),
                    decoration: const InputDecoration(
                      prefixIcon: Icon(Icons.search),
                      hintText: 'Search countries, Indian states, cities',
                      border: OutlineInputBorder(),
                    ),
                  ),
                  const SizedBox(height: 8),
                  Expanded(
                    child: ListView.builder(
                      itemCount: results.length,
                      itemBuilder: (context, index) {
                        final entry = results[index];
                        final guideId = entry['guide_id'] as String?;
                        final isAvailable = guideId != null &&
                            (_destinations.containsKey(guideId) ||
                                OfflineDatabaseService.instance
                                    .hasDownloadedPackage(guideId));
                        final package =
                            entry['package'] as Map<String, dynamic>?;
                        final isDownloadable = !isAvailable && package != null;
                        final needsUpdate = isAvailable &&
                            entry['needs_update'] == true &&
                            package != null;
                        final subtitle = needsUpdate
                            ? 'Update available · guide and photos · about ${_packageSizeLabel(package)}'
                            : isAvailable
                                ? entry['kind'] == 'Country'
                                    ? 'Offline city guide: ${_guideDisplayName(guideId)} · ${entry['country']}'
                                    : entry['kind'] == 'Indian state' ||
                                            entry['kind'] ==
                                                'Indian union territory'
                                        ? 'Offline regional guide: ${entry['name']}, India'
                                        : entry['kind'] == 'City guide'
                                            ? 'Offline city guide · ${entry['country']}'
                                            : 'Offline ${entry['kind']?.toString().toLowerCase()} · ${entry['country']}'
                                : isDownloadable
                                    ? '${entry['kind']} · Download for offline use · about ${_packageSizeLabel(package)}'
                                    : '${entry['kind']} · Guide not published yet';
                        return ListTile(
                          leading: Icon(
                            isAvailable
                                ? Icons.offline_pin
                                : isDownloadable
                                    ? Icons.download
                                    : Icons.public,
                            color: isAvailable
                                ? const Color(0xFF83D7A2)
                                : isDownloadable
                                    ? const Color(0xFFB6E8C8)
                                    : Colors.white54,
                          ),
                          title: Text('${entry['name']}'),
                          subtitle: Text(subtitle),
                          trailing: needsUpdate
                              ? IconButton(
                                  tooltip: 'Update guide and photos',
                                  icon: const Icon(Icons.system_update_alt,
                                      color: Color(0xFF83D7A2)),
                                  onPressed: () {
                                    Navigator.of(dialogContext).pop();
                                    _downloadGuide(package);
                                  },
                                )
                              : null,
                          onTap: () {
                            if (isAvailable) {
                              _selectDestination(guideId);
                              Navigator.of(dialogContext).pop();
                              final contentText =
                                  '${entry['content_text'] ?? ''}'.trim();
                              if (contentText.isNotEmpty) {
                                Future<void>.delayed(Duration.zero, () {
                                  if (mounted)
                                    _showCatalogResult(entry, contentText);
                                });
                              }
                            } else if (isDownloadable) {
                              Navigator.of(dialogContext).pop();
                              _downloadGuide(package);
                            } else {
                              ScaffoldMessenger.of(context).showSnackBar(
                                SnackBar(
                                  content: Text(
                                      'The ${entry['name']} guide has not been published yet. This catalog entry does not contain guide content.'),
                                ),
                              );
                            }
                          },
                        );
                      },
                    ),
                  ),
                  const Text(
                    'Download a published pack to save its guide and photos for offline use.',
                    style: TextStyle(fontSize: 11, color: Colors.white60),
                  ),
                ],
              ),
            ),
            actions: [
              TextButton(
                onPressed: () => Navigator.of(dialogContext).pop(),
                child: const Text('Close'),
              ),
            ],
          );
        },
      ),
    );
    controller.dispose();
  }

  String _guideDisplayName(String id) => switch (id) {
        'nyc' => 'New York City',
        'tokyo' => 'Tokyo',
        'paris' => 'Paris',
        'bali' => 'Bali',
        'rome' => 'Rome',
        'dubai' => 'Dubai',
        'goa' => 'Goa',
        'london' => 'London',
        _ => OfflineDatabaseService.instance.downloadedDestinationName(id) ??
            id.replaceAll('_', ' '),
      };

  void _showCatalogResult(Map<String, dynamic> entry, String content) {
    showDialog<void>(
      context: context,
      builder: (context) => AlertDialog(
        backgroundColor: const Color(0xFF13231A),
        title: Text('${entry['name']}'),
        content: SingleChildScrollView(child: Text(content)),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(),
            child: const Text('Close'),
          ),
        ],
      ),
    );
  }

  String _packageSizeLabel(Map<String, dynamic> package) {
    var bytes = (package['size_bytes'] as num?)?.toInt() ?? 0;
    for (final asset
        in (package['image_assets'] as List<dynamic>? ?? const [])) {
      if (asset is Map) bytes += (asset['size_bytes'] as num?)?.toInt() ?? 0;
    }
    if (bytes >= 1024 * 1024) {
      return '${(bytes / (1024 * 1024)).toStringAsFixed(1)} MB';
    }
    return '${(bytes / 1024).ceil()} KB';
  }

  Future<void> _downloadGuide(Map<String, dynamic> package) async {
    final packageName = '${package['name'] ?? 'guide'}';
    showDialog<void>(
      context: context,
      barrierDismissible: false,
      builder: (context) => AlertDialog(
        backgroundColor: const Color(0xFF13231A),
        content: Row(
          children: [
            const CircularProgressIndicator(),
            const SizedBox(width: 18),
            Expanded(child: Text('Downloading $packageName guide and photos…')),
          ],
        ),
      ),
    );
    try {
      final installed = await GuidePackageService.instance.download(package);
      await OfflineDatabaseService.instance.registerDownloadedPackage(
        destinationId: installed.destinationId,
        name: '${installed.manifest['manifest']?['name'] ?? packageName}',
        version: (installed.manifest['manifest']?['version'] as num).toInt(),
        manifestPath: installed.manifestPath,
        databasePath: installed.databasePath,
      );
      if (!mounted) return;
      Navigator.of(context, rootNavigator: true).pop();
      _selectDestination(installed.destinationId);
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('$packageName is saved for offline use.')),
      );
    } catch (error) {
      if (!mounted) return;
      Navigator.of(context, rootNavigator: true).pop();
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Download failed: $error')),
      );
    }
  }

  void _selectDestination(String? id) {
    if (id == null || id == _destinationId) return;
    setState(() {
      _destinationId = id;
      _guide = _loadGuide(id);
    });
    OfflineDatabaseService.instance.setDestination(id);
    widget.onDestinationChanged(id);
  }

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<Map<String, dynamic>>(
      future: _guide,
      builder: (context, snapshot) {
        if (snapshot.hasError) {
          return const Center(
              child: Text('Could not load this offline guide.'));
        }
        if (!snapshot.hasData) {
          return const Center(child: CircularProgressIndicator());
        }
        final guide = snapshot.data!;
        final manifest = guide['manifest'] as Map<String, dynamic>;
        final overview = guide['overview'] as Map<String, dynamic>;
        final currency = overview['currency'] as Map<String, dynamic>;
        final emergencies =
            overview['emergency_numbers'] as Map<String, dynamic>;
        final landmarks =
            (guide['landmarks'] as List<dynamic>).cast<Map<String, dynamic>>();
        final foods =
            (guide['foods'] as List<dynamic>).cast<Map<String, dynamic>>();
        return ListView(
          padding: const EdgeInsets.all(16),
          children: [
            // Destination Banner
            LiquidGlassSurface(
              padding: const EdgeInsets.all(16),
              radius: 16,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text('CURRENT DESTINATION',
                      style: TextStyle(
                          color: Color(0xFF83D7A2),
                          fontSize: 11,
                          fontWeight: FontWeight.bold,
                          letterSpacing: 1.2)),
                  const SizedBox(height: 4),
                  Text('${manifest['name']}, ${manifest['country']}',
                      style: const TextStyle(
                          fontSize: 22,
                          fontWeight: FontWeight.bold,
                          color: Colors.white)),
                  const SizedBox(height: 8),
                  DropdownButtonFormField<String>(
                    value: _destinationId,
                    decoration: const InputDecoration(
                      labelText: 'Choose an offline destination',
                      border: OutlineInputBorder(),
                      isDense: true,
                    ),
                    items: {
                      ..._destinations.keys,
                      ...OfflineDatabaseService
                          .instance.downloadedDestinationIds,
                    }.map((id) {
                      final title = id == 'nyc'
                          ? 'New York City'
                          : '${id[0].toUpperCase()}${id.substring(1)}';
                      return DropdownMenuItem(value: id, child: Text(title));
                    }).toList(),
                    onChanged: _selectDestination,
                  ),
                  const SizedBox(height: 8),
                  OutlinedButton.icon(
                    onPressed: _openDestinationSearch,
                    icon: const Icon(Icons.search),
                    label: const Text('Search all countries and Indian states'),
                  ),
                  const SizedBox(height: 6),
                  Text(overview['tagline'] as String? ?? '',
                      style: const TextStyle(fontSize: 12, color: Colors.grey)),
                  const Divider(color: Colors.white12, height: 24),
                  Text('Currency: ${currency['code']} (${currency['symbol']})',
                      style:
                          const TextStyle(fontSize: 12, color: Colors.white70)),
                  const SizedBox(height: 4),
                  Text('Tipping: ${currency['tipping_culture']}',
                      style:
                          const TextStyle(fontSize: 12, color: Colors.white70)),
                  const SizedBox(height: 4),
                  Text('Emergency: ${emergencies.values.join(' • ')}',
                      style:
                          const TextStyle(fontSize: 12, color: Colors.white70)),
                  if ((overview['best_time_to_visit'] as String? ?? '')
                      .isNotEmpty) ...[
                    const SizedBox(height: 8),
                    _overviewLine(Icons.calendar_month, 'Best time',
                        overview['best_time_to_visit'] as String),
                  ],
                  if ((overview['getting_around'] as String? ?? '')
                      .isNotEmpty) ...[
                    const SizedBox(height: 6),
                    _overviewLine(Icons.directions_transit, 'Getting around',
                        overview['getting_around'] as String),
                  ],
                  if ((overview['local_payment_tip'] as String? ?? '')
                      .isNotEmpty) ...[
                    const SizedBox(height: 6),
                    _overviewLine(Icons.payments_outlined, 'Paying locally',
                        overview['local_payment_tip'] as String),
                  ],
                  const SizedBox(height: 10),
                  const Row(
                    children: [
                      Icon(Icons.offline_pin,
                          size: 16, color: Color(0xFF34D399)),
                      SizedBox(width: 6),
                      Text('Guide is bundled for offline use',
                          style: TextStyle(
                              fontSize: 12, color: Color(0xFF34D399))),
                    ],
                  ),
                ],
              ),
            ),
            const SizedBox(height: 20),
            const Text('Must-See Landmarks · tap a card for tips',
                style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
            const SizedBox(height: 12),
            ...landmarks.map((landmark) => _buildLandmarkCard(
                  title:
                      '${landmark['name'] ?? 'Landmark'}${landmark['local_name'] == null ? '' : ' (${landmark['local_name']})'}',
                  area: landmark['neighborhood'] as String? ??
                      landmark['category'] as String? ??
                      '',
                  desc: landmark['description'] as String? ?? '',
                  tip: _firstTip(landmark['tips']),
                  imageAsset: landmark['image_asset'] as String? ??
                      _landmarkImage(landmark['id'] as String? ?? ''),
                  attributes: landmark['visitor_attributes'] is Map
                      ? Map<String, dynamic>.from(
                          landmark['visitor_attributes'] as Map)
                      : const {},
                  imageCredit: landmark['image_credit'] as String?,
                )),
            const SizedBox(height: 20),
            const Text('Local Food · tap a card for details',
                style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
            const SizedBox(height: 12),
            ...foods.map((food) => _buildFoodCard(
                  title:
                      '${food['name'] ?? 'Local food'}${food['local_name'] == null ? '' : ' (${food['local_name']})'}',
                  price: food['price_range'] as String? ??
                      food['price_estimate'] as String? ??
                      'Check local menus',
                  where: food['where_to_try'] as String? ??
                      (food['recommended_spots'] is List
                          ? (food['recommended_spots'] as List).join(', ')
                          : ''),
                  description: food['description'] as String? ?? '',
                  imageAsset: food['image_asset'] as String?,
                  attributes: food['food_attributes'] is Map
                      ? Map<String, dynamic>.from(
                          food['food_attributes'] as Map)
                      : const {},
                  imageCredit: food['image_credit'] as String?,
                )),
          ],
        );
      },
    );
  }

  String _firstTip(dynamic tips) {
    if (tips is List && tips.isNotEmpty && tips.first is String)
      return tips.first as String;
    return '';
  }

  Widget _overviewLine(IconData icon, String label, String value) => Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(icon, size: 15, color: const Color(0xFF8BC49A)),
          const SizedBox(width: 7),
          Expanded(
            child: Text('$label: $value',
                style: const TextStyle(
                    fontSize: 12, color: Colors.white70, height: 1.35)),
          ),
        ],
      );

  String? _landmarkImage(String id) {
    const images = <String, String>{
      'sensoji_temple': 'assets/images/sensoji-pagoda.jpg',
      'akihabara_electric': 'assets/images/akihabara-night.jpg',
      'akihabara_electric_town': 'assets/images/akihabara-night.jpg',
      'tsukiji_outer_market': 'assets/images/tsukiji-market.jpg',
      'tokyo_skytree': 'assets/images/tokyo-skytree.jpg',
    };
    return images[id];
  }

  Widget _guideArtwork({
    required String title,
    required bool food,
    String? imageAsset,
    double height = 132,
  }) {
    final normalizedTitle = title.toLowerCase();
    final icon = food
        ? (normalizedTitle.contains('noodle') ||
                normalizedTitle.contains('pasta')
            ? Icons.ramen_dining
            : normalizedTitle.contains('tea') ||
                    normalizedTitle.contains('coffee')
                ? Icons.coffee
                : normalizedTitle.contains('bread') ||
                        normalizedTitle.contains('cake') ||
                        normalizedTitle.contains('pastry')
                    ? Icons.bakery_dining
                    : Icons.restaurant)
        : normalizedTitle.contains('temple') ||
                normalizedTitle.contains('basilica') ||
                normalizedTitle.contains('cathedral')
            ? Icons.temple_buddhist
            : normalizedTitle.contains('bridge')
                ? Icons.account_balance
                : normalizedTitle.contains('park') ||
                        normalizedTitle.contains('forest')
                    ? Icons.park
                    : normalizedTitle.contains('museum')
                        ? Icons.museum
                        : normalizedTitle.contains('fort') ||
                                normalizedTitle.contains('castle')
                            ? Icons.castle
                            : Icons.location_city;
    const palettes = [
      [Color(0xFF407A56), Color(0xFF293B2E)],
      [Color(0xFF6D6847), Color(0xFF373A2B)],
      [Color(0xFF815C49), Color(0xFF3D3028)],
    ];
    final paletteSeed =
        normalizedTitle.codeUnits.fold<int>(0, (sum, c) => sum + c);
    final colors = palettes[paletteSeed % palettes.length];
    Widget fallback() => DecoratedBox(
          decoration: BoxDecoration(
            gradient: LinearGradient(
              colors: colors,
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
            ),
          ),
          child: Stack(
            children: [
              Positioned(
                right: 18,
                top: 8,
                child: Icon(icon, size: height * .72, color: Colors.white12),
              ),
              Align(
                alignment: Alignment.bottomLeft,
                child: Padding(
                  padding: const EdgeInsets.all(12),
                  child: Text(
                    title,
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 13,
                      fontWeight: FontWeight.w600,
                      shadows: [Shadow(color: Colors.black54, blurRadius: 8)],
                    ),
                  ),
                ),
              ),
            ],
          ),
        );

    return SizedBox(
      height: height,
      width: double.infinity,
      child: imageAsset == null
          ? fallback()
          : imageAsset.startsWith('/')
              ? Image.file(
                  File(imageAsset),
                  fit: BoxFit.cover,
                  errorBuilder: (_, __, ___) => fallback(),
                )
              : Image.asset(
                  imageAsset,
                  fit: BoxFit.cover,
                  errorBuilder: (_, __, ___) => fallback(),
                ),
    );
  }

  void _showGuideDetails({
    required String title,
    required String area,
    required String description,
    required bool food,
    String? tip,
    String? price,
    String? where,
    String? imageAsset,
    String? imageCredit,
    Map<String, dynamic> attributes = const {},
  }) {
    showModalBottomSheet<void>(
      context: context,
      isScrollControlled: true,
      backgroundColor: const Color(0xFF1B2820),
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(24)),
      ),
      builder: (context) => SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.only(bottom: 20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisSize: MainAxisSize.min,
            children: [
              ClipRRect(
                borderRadius:
                    const BorderRadius.vertical(top: Radius.circular(24)),
                child: _guideArtwork(
                  title: title,
                  food: food,
                  imageAsset: imageAsset,
                  height: 210,
                ),
              ),
              Padding(
                padding: const EdgeInsets.fromLTRB(20, 18, 20, 12),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(title,
                        style: const TextStyle(
                            fontSize: 21, fontWeight: FontWeight.bold)),
                    if (area.isNotEmpty) ...[
                      const SizedBox(height: 6),
                      Text(area,
                          style: const TextStyle(
                              color: Color(0xFF83D7A2), fontSize: 13)),
                    ],
                    const SizedBox(height: 12),
                    Text(description,
                        style: const TextStyle(fontSize: 14, height: 1.5)),
                    if (price != null && price.isNotEmpty) ...[
                      const SizedBox(height: 12),
                      Text('Typical price: $price'),
                    ],
                    if (where != null && where.isNotEmpty) ...[
                      const SizedBox(height: 8),
                      Text('Where to try: $where'),
                    ],
                    if (tip != null && tip.isNotEmpty) ...[
                      const SizedBox(height: 12),
                      Text('Local tip: $tip',
                          style: const TextStyle(
                              color: Color(0xFFB6E8C8), height: 1.4)),
                    ],
                    if (imageCredit != null && imageCredit.isNotEmpty) ...[
                      const SizedBox(height: 8),
                      Text('Photo: $imageCredit',
                          style: const TextStyle(
                              fontSize: 10, color: Colors.white54)),
                    ],
                    ...attributes.entries
                        .where(
                            (entry) => entry.value.toString().trim().isNotEmpty)
                        .map((entry) => Padding(
                              padding: const EdgeInsets.only(top: 9),
                              child: Text(
                                  '${_attributeLabel(entry.key)}: ${entry.value}',
                                  style: const TextStyle(
                                      fontSize: 13,
                                      color: Colors.white70,
                                      height: 1.4)),
                            )),
                    const SizedBox(height: 14),
                    SizedBox(
                      width: double.infinity,
                      child: FilledButton(
                        onPressed: () => Navigator.pop(context),
                        child: const Text('Done'),
                      ),
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  String _attributeLabel(String key) => key
      .replaceAll('_', ' ')
      .split(' ')
      .map((word) =>
          word.isEmpty ? word : '${word[0].toUpperCase()}${word.substring(1)}')
      .join(' ');

  Widget _buildLandmarkCard(
      {required String title,
      required String area,
      required String desc,
      required String tip,
      String? imageAsset,
      Map<String, dynamic> attributes = const {},
      String? imageCredit}) {
    return InkWell(
      onTap: () => _showGuideDetails(
        title: title,
        area: area,
        description: desc,
        food: false,
        tip: tip,
        imageAsset: imageAsset,
        imageCredit: imageCredit,
        attributes: attributes,
      ),
      borderRadius: BorderRadius.circular(14),
      child: LiquidGlassSurface(
        margin: const EdgeInsets.only(bottom: 12),
        radius: 12,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            ClipRRect(
              borderRadius:
                  const BorderRadius.vertical(top: Radius.circular(12)),
              child: _guideArtwork(
                title: title,
                food: false,
                imageAsset: imageAsset,
              ),
            ),
            Padding(
              padding: const EdgeInsets.all(14),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(title,
                          style: const TextStyle(
                              fontWeight: FontWeight.bold,
                              fontSize: 15,
                              color: Colors.white)),
                      Text(area,
                          style: const TextStyle(
                              color: Color(0xFF83D7A2), fontSize: 12)),
                    ],
                  ),
                  const SizedBox(height: 6),
                  Text(desc,
                      style:
                          const TextStyle(fontSize: 12, color: Colors.white70)),
                  const SizedBox(height: 8),
                  Row(
                    children: [
                      const Icon(Icons.lightbulb_outline,
                          size: 14, color: Colors.amber),
                      const SizedBox(width: 4),
                      Expanded(
                          child: Text(tip,
                              style: const TextStyle(
                                  fontSize: 11, color: Colors.amberAccent))),
                    ],
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildFoodCard(
      {required String title,
      required String price,
      required String where,
      required String description,
      String? imageAsset,
      Map<String, dynamic> attributes = const {},
      String? imageCredit}) {
    return InkWell(
      onTap: () => _showGuideDetails(
        title: title,
        area: where,
        description: description,
        food: true,
        price: price,
        where: where,
        imageAsset: imageAsset,
        imageCredit: imageCredit,
        attributes: attributes,
      ),
      borderRadius: BorderRadius.circular(14),
      child: LiquidGlassSurface(
        margin: const EdgeInsets.only(bottom: 10),
        radius: 12,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            ClipRRect(
              borderRadius:
                  const BorderRadius.vertical(top: Radius.circular(12)),
              child: _guideArtwork(
                title: title,
                food: true,
                imageAsset: imageAsset,
              ),
            ),
            Padding(
              padding: const EdgeInsets.all(12),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(title,
                            maxLines: 2,
                            overflow: TextOverflow.ellipsis,
                            style: const TextStyle(
                                fontWeight: FontWeight.bold,
                                color: Colors.white)),
                        if (description.isNotEmpty) ...[
                          const SizedBox(height: 4),
                          Text(description,
                              maxLines: 3,
                              overflow: TextOverflow.ellipsis,
                              style: const TextStyle(
                                  fontSize: 11, color: Colors.white70)),
                        ],
                        if (where.isNotEmpty) ...[
                          const SizedBox(height: 4),
                          Text('Where: $where',
                              maxLines: 2,
                              overflow: TextOverflow.ellipsis,
                              style: const TextStyle(
                                  fontSize: 11, color: Colors.white54)),
                        ],
                      ],
                    ),
                  ),
                  const SizedBox(width: 10),
                  Container(
                    padding:
                        const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                    decoration: BoxDecoration(
                      color: const Color(0xFF10B981).withOpacity(0.2),
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Text(price,
                        style: const TextStyle(
                            color: Color(0xFF34D399),
                            fontSize: 11,
                            fontWeight: FontWeight.bold)),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

// 2. AI COPILOT SCREEN
class AICopilotScreen extends StatefulWidget {
  const AICopilotScreen({super.key});

  @override
  State<AICopilotScreen> createState() => _AICopilotScreenState();
}

class _AICopilotScreenState extends State<AICopilotScreen> {
  static const _suggestedQuestions = <String>[
    'What landmarks can I visit?',
    'What local food should I try?',
    'Which hotels are in this guide?',
    'How do I get from the airport?',
    'What currency is used? Is tipping expected?',
    'What emergency numbers should I know?',
    'What local customs should I know?',
    'How do I say thank you?',
  ];

  bool _isAnswering = false;
  final ScrollController _messagesScrollController = ScrollController();
  final List<Map<String, String>> _messages = [
    {
      'sender': 'bot',
      'text':
          'Hi! I’m SkyMate Copilot. Tap any built-in question below to get an answer from your offline destination guide.'
    }
  ];

  Future<void> _sendMessage(String query) async {
    if (query.trim().isEmpty || _isAnswering) return;
    setState(() {
      _isAnswering = true;
      _messages.add({'sender': 'user', 'text': query});
    });
    _scrollMessagesToBottom();

    // Query on-device SQLite FTS5 database
    List<Map<String, dynamic>> results;
    Object? searchError;
    try {
      results =
          await OfflineDatabaseService.instance.searchOfflineKnowledge(query);
    } catch (error) {
      searchError = error;
      results = [];
    }
    if (!mounted) return;
    setState(() {
      if (results.isNotEmpty) {
        final destination = OfflineDatabaseService.instance.destinationName;
        final buffer =
            StringBuffer('Found in your offline $destination guide:\n\n');
        for (final r in results.take(3)) {
          buffer
              .writeln('• ${r['title']} (${r['entity_type']}): ${r['body']}\n');
        }
        _messages.add({'sender': 'bot', 'text': buffer.toString()});
      } else {
        _messages.add({
          'sender': 'bot',
          'text': searchError == null
              ? 'I couldn’t find that in the offline ${OfflineDatabaseService.instance.destinationName} guide yet. Try another quick question below.'
              : 'I couldn’t open the offline guide just now. Please tap the question once more.',
        });
      }
      _isAnswering = false;
    });
    _scrollMessagesToBottom();
  }

  void _scrollMessagesToBottom() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!_messagesScrollController.hasClients) return;
      _messagesScrollController.animateTo(
        _messagesScrollController.position.maxScrollExtent,
        duration: const Duration(milliseconds: 250),
        curve: Curves.easeOut,
      );
    });
  }

  @override
  void dispose() {
    _messagesScrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        Expanded(
          child: ListView.builder(
            controller: _messagesScrollController,
            padding: const EdgeInsets.all(16),
            itemCount: _messages.length,
            itemBuilder: (context, idx) {
              final m = _messages[idx];
              final isUser = m['sender'] == 'user';
              return Align(
                alignment:
                    isUser ? Alignment.centerRight : Alignment.centerLeft,
                child: Container(
                  margin: const EdgeInsets.only(bottom: 12),
                  padding: const EdgeInsets.all(14),
                  constraints: BoxConstraints(
                      maxWidth: MediaQuery.of(context).size.width * 0.78),
                  decoration: BoxDecoration(
                    color: isUser
                        ? const Color(0xFF407A56)
                        : const Color(0xFF25352B),
                    borderRadius: BorderRadius.circular(14),
                    border: isUser ? null : Border.all(color: Colors.white10),
                  ),
                  child: Text(m['text']!,
                      style: const TextStyle(fontSize: 13, height: 1.4)),
                ),
              );
            },
          ),
        ),
        Container(
          padding: const EdgeInsets.fromLTRB(12, 8, 12, 6),
          decoration: const BoxDecoration(
            color: Color(0xFF1B2820),
            border: Border(top: BorderSide(color: Colors.white10)),
          ),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisSize: MainAxisSize.min,
            children: [
              Row(
                children: [
                  const Expanded(
                    child: Text(
                      'QUICK QUESTIONS · WORKS OFFLINE',
                      style: TextStyle(
                        color: Color(0xFF83D7A2),
                        fontSize: 10,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                  if (_isAnswering)
                    const SizedBox(
                      width: 16,
                      height: 16,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    ),
                ],
              ),
              const SizedBox(height: 6),
              SizedBox(
                height: 184,
                child: GridView.builder(
                  padding: EdgeInsets.zero,
                  physics: const BouncingScrollPhysics(),
                  gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                    crossAxisCount: 2,
                    crossAxisSpacing: 8,
                    mainAxisSpacing: 6,
                    childAspectRatio: 3.5,
                  ),
                  itemCount: _suggestedQuestions.length,
                  itemBuilder: (context, index) => OutlinedButton(
                    onPressed: _isAnswering
                        ? null
                        : () => _sendMessage(_suggestedQuestions[index]),
                    style: OutlinedButton.styleFrom(
                      foregroundColor: Colors.white,
                      disabledForegroundColor: Colors.white54,
                      backgroundColor: const Color(0xFF25352B),
                      minimumSize: const Size(0, 36),
                      tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                      padding: const EdgeInsets.symmetric(horizontal: 8),
                      side: const BorderSide(color: Colors.white10),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(10),
                      ),
                    ),
                    child: Text(
                      _suggestedQuestions[index],
                      maxLines: 2,
                      overflow: TextOverflow.ellipsis,
                      textAlign: TextAlign.left,
                      style: const TextStyle(fontSize: 10.5, height: 1.15),
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

// 3. PHRASES SCREEN
class PhrasesScreen extends StatefulWidget {
  const PhrasesScreen({super.key});

  @override
  State<PhrasesScreen> createState() => _PhrasesScreenState();
}

class _PhrasesScreenState extends State<PhrasesScreen> {
  late Future<List<Map<String, dynamic>>> _phrases;

  @override
  void initState() {
    super.initState();
    _phrases = OfflineDatabaseService.instance.getPhrases();
  }

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<List<Map<String, dynamic>>>(
      future: _phrases,
      builder: (context, snapshot) {
        if (snapshot.hasError)
          return const Center(child: Text('Could not load offline phrases.'));
        if (!snapshot.hasData)
          return const Center(child: CircularProgressIndicator());
        final phrases = snapshot.data!;
        if (phrases.isEmpty)
          return const Center(
              child: Text('No phrases are available in this guide yet.'));
        return ListView.builder(
          padding: const EdgeInsets.all(16),
          itemCount: phrases.length,
          itemBuilder: (context, idx) {
            final p = phrases[idx];
            final translated = p['translated'] ?? p['phrase'] ?? '';
            final english = p['english'] ?? 'Phrase';
            final hasSeparateTranslation = translated.toString().trim().isNotEmpty &&
                translated.toString().trim().toLowerCase() !=
                    english.toString().trim().toLowerCase();
            final phonetic = p['phonetic'] ?? p['pronunciation'] ?? '';
            final tip = p['context_tip'] ?? p['tip'] ?? p['category'] ?? '';
            final category = p['category']?.toString() ?? '';
            return Card(
              color: const Color(0xFF25352B),
              margin: const EdgeInsets.only(bottom: 12),
              shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12)),
              child: Padding(
                padding: const EdgeInsets.all(14),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    if (category.isNotEmpty) ...[
                      Container(
                        padding: const EdgeInsets.symmetric(
                            horizontal: 9, vertical: 4),
                        decoration: BoxDecoration(
                          color: const Color(0xFF407A56).withOpacity(0.3),
                          borderRadius: BorderRadius.circular(20),
                        ),
                        child: Text(category,
                            style: const TextStyle(
                                fontSize: 10, color: Color(0xFFB4D9B9))),
                      ),
                      const SizedBox(height: 8),
                    ],
                    Text('$english',
                        style: const TextStyle(
                            fontSize: 12,
                            color: Color(0xFF83D7A2),
                            fontWeight: FontWeight.w600)),
                    if (hasSeparateTranslation) ...[
                      const SizedBox(height: 4),
                      Text('$translated',
                          style: const TextStyle(
                              fontSize: 20,
                              fontWeight: FontWeight.bold,
                              color: Colors.white)),
                    ],
                    if ('$phonetic'.isNotEmpty)
                      Text('$phonetic',
                          style: const TextStyle(
                              fontSize: 13,
                              color: Colors.amberAccent,
                              fontStyle: FontStyle.italic)),
                    const SizedBox(height: 8),
                    Text('$tip',
                        style: const TextStyle(
                            fontSize: 11, color: Colors.white60)),
                  ],
                ),
              ),
            );
          },
        );
      },
    );
  }
}

// 4. QUIZ SCREEN
class QuizScreen extends StatefulWidget {
  const QuizScreen({super.key});

  @override
  State<QuizScreen> createState() => _QuizScreenState();
}

class _QuizScreenState extends State<QuizScreen> {
  int _score = 0;
  final Map<String, bool> _answeredQuestions = {};
  final Map<String, int> _selectedAnswers = {};
  late Future<List<Map<String, dynamic>>> _quizzes;

  @override
  void initState() {
    super.initState();
    _quizzes = OfflineDatabaseService.instance.getQuizzes();
  }

  void _onAnswer(bool correct, String quizId, int selectedIndex) {
    if (_answeredQuestions.containsKey(quizId)) return;
    setState(() {
      _answeredQuestions[quizId] = correct;
      _selectedAnswers[quizId] = selectedIndex;
      if (correct) _score++;
    });
    if (correct) {
      SyncQueueManager.instance.recordEvent(
        action: 'QUIZ_COMPLETED',
        payload: {'quiz_id': quizId, 'score': _score},
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<List<Map<String, dynamic>>>(
      future: _quizzes,
      builder: (context, snapshot) {
        if (snapshot.hasError) {
          return const Center(child: Text('Could not load offline quizzes.'));
        }
        if (!snapshot.hasData) {
          return const Center(child: CircularProgressIndicator());
        }
        final questions = <Map<String, dynamic>>[];
        for (final quiz in snapshot.data!) {
          final raw = quiz['questions_json'];
          if (raw is String) {
            final decoded = jsonDecode(raw);
            if (decoded is List) {
              questions.addAll(decoded.cast<Map<String, dynamic>>());
            }
          }
        }
        if (questions.isEmpty) {
          return const Center(
            child: Text('No quiz questions are available in this guide yet.'),
          );
        }
        return ListView(
          padding: const EdgeInsets.all(16),
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  '${OfflineDatabaseService.instance.destinationName} Trivia',
                  style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                Text(
                  'Score: $_score / ${questions.length}',
                  style: const TextStyle(
                    fontSize: 14,
                    fontWeight: FontWeight.bold,
                    color: Colors.amber,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),
            ...questions.map((question) {
              final id = question['id']?.toString() ?? 'question';
              final rawOptions =
                  question['options'] as List<dynamic>? ?? const [];
              return _buildQuestion(
                id: id,
                question: question['question']?.toString() ?? 'Travel question',
                options: rawOptions.map((option) => option.toString()).toList(),
                correctIndex: (question['correct_index'] ??
                    question['correct_option_index'] ??
                    0) as int,
                explanation: question['explanation']?.toString() ?? '',
              );
            }),
          ],
        );
      },
    );
  }

  Widget _buildQuestion({
    required String id,
    required String question,
    required List<String> options,
    required int correctIndex,
    required String explanation,
  }) {
    final hasAnswered = _answeredQuestions.containsKey(id);
    final wasCorrect = _answeredQuestions[id] ?? false;
    final selectedIndex = _selectedAnswers[id];
    final validCorrectIndex =
        correctIndex >= 0 && correctIndex < options.length ? correctIndex : -1;

    return Container(
      margin: const EdgeInsets.only(bottom: 16),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: const Color(0xFF25352B),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            question,
            style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 14),
          ),
          const SizedBox(height: 10),
          ...List.generate(options.length, (idx) {
            var color = const Color(0xFF1B2820);
            if (hasAnswered && idx == validCorrectIndex) {
              color = const Color(0xFF047857);
            }
            if (hasAnswered && idx == selectedIndex && !wasCorrect) {
              color = const Color(0xFFB91C1C);
            }
            return Container(
              margin: const EdgeInsets.only(bottom: 6),
              width: double.infinity,
              child: ElevatedButton(
                style: ElevatedButton.styleFrom(
                  backgroundColor: color,
                  disabledBackgroundColor: color,
                  foregroundColor: Colors.white,
                  disabledForegroundColor: Colors.white,
                  alignment: Alignment.centerLeft,
                  padding: const EdgeInsets.symmetric(
                    horizontal: 12,
                    vertical: 10,
                  ),
                ),
                onPressed: hasAnswered
                    ? null
                    : () => _onAnswer(idx == validCorrectIndex, id, idx),
                child: Text(
                  options[idx],
                  style: const TextStyle(fontSize: 12, color: Colors.white),
                ),
              ),
            );
          }),
          if (hasAnswered) ...[
            const SizedBox(height: 8),
            Text(
              wasCorrect
                  ? 'Correct!'
                  : 'Not quite. The highlighted answer is correct.',
              style: TextStyle(
                color: wasCorrect
                    ? const Color(0xFF34D399)
                    : const Color(0xFFFCA5A5),
                fontWeight: FontWeight.bold,
              ),
            ),
            if (explanation.isNotEmpty) ...[
              const SizedBox(height: 4),
              Text(
                explanation,
                style: const TextStyle(color: Colors.white70, fontSize: 12),
              ),
            ],
          ],
        ],
      ),
    );
  }
}
