import 'dart:io';
import 'dart:convert';
import 'package:path/path.dart';
import 'package:path_provider/path_provider.dart';
import 'package:http/http.dart' as http;
import 'package:uuid/uuid.dart';

class SyncQueueManager {
  static final SyncQueueManager instance = SyncQueueManager._init();
  final List<Map<String, dynamic>> _queue = [];
  final String _deviceId = 'flutter_mobile_client';
  final String _syncUrl = const String.fromEnvironment('SKYMATE_SYNC_URL');
  late final Future<void> _ready = _loadQueue();
  Future<void> _writeInProgress = Future.value();

  SyncQueueManager._init();

  Future<void> initialize() => _ready;

  int get pendingEventsCount => _queue.length;

  void recordEvent({required String action, required Map<String, dynamic> payload}) {
    final event = {
      'event_id': 'evt_${const Uuid().v4()}',
      'device_id': _deviceId,
      'timestamp': DateTime.now().millisecondsSinceEpoch,
      'action': action,
      'payload': payload,
    };
    _queue.add(event);
    _persistQueue();
  }

  Future<bool> flushQueue({String userId = 'usr_mobile_default'}) async {
    await _ready;
    if (_queue.isEmpty) return true;
    if (_syncUrl.isEmpty) return false;

    final batch = List<Map<String, dynamic>>.from(_queue);

    try {
      final response = await http.post(
        Uri.parse(_syncUrl),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'user_id': userId,
          'events': batch,
        }),
      );

      if (response.statusCode >= 200 && response.statusCode < 300) {
        final result = jsonDecode(response.body);
        if (result is! Map || result['offline'] == true || result['failed_count'] != 0) return false;
        final syncedIds = result['synced_event_ids'];
        if (syncedIds is! List || syncedIds.isEmpty) return false;
        final acknowledged = syncedIds.toSet();
        _queue.removeWhere((event) => acknowledged.contains(event['event_id']));
        await _persistQueue();
        return batch.every((event) => acknowledged.contains(event['event_id']));
      }
      return false;
    } catch (e) {
      // Still offline; events safely stay in queue
      return false;
    }
  }

  Future<File> _queueFile() async {
    final directory = await getApplicationDocumentsDirectory();
    return File(join(directory.path, 'skymate_sync_queue.json'));
  }

  Future<void> _loadQueue() async {
    try {
      final file = await _queueFile();
      if (!await file.exists()) return;
      final decoded = jsonDecode(await file.readAsString());
      if (decoded is List) {
        _queue
          ..clear()
          ..addAll(decoded.whereType<Map>().map((event) => Map<String, dynamic>.from(event)));
      }
    } catch (_) {
      // Keep the app usable if a stale or corrupt queue file cannot be read.
    }
  }

  Future<void> _persistQueue() {
    final snapshot = jsonEncode(_queue);
    _writeInProgress = _writeInProgress.then((_) async {
      try {
        final file = await _queueFile();
        await file.writeAsString(snapshot, flush: true);
      } catch (_) {
        // Events remain available in memory for the current session.
      }
    });
    return _writeInProgress;
  }
}
