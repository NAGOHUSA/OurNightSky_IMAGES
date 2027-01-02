#!/usr/bin/env python3
"""Mocked tests for ons-live.py: main stream unchanged, vertical opt-in, titles, stagger."""
import importlib.util
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('ons_live', ROOT / 'ons-live.py')
live = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(live)


class FakeYT:
    def __init__(self):
        self.calls = []
        self.streams = [
            {'id': 'main-stream', 'status': {'streamStatus': 'active'},
             'snippet': {'title': 'Our Night Sky'},
             'cdn': {'ingestionInfo': {'ingestionAddress': 'rtmp://a.rtmp.youtube.com/live2', 'streamName': 'MAINKEY'}}},
        ]
        self.broadcasts_active = [
            {'id': 'main-live', 'status': {'lifeCycleStatus': 'live'},
             'snippet': {'title': 'Jupiter Tonight 🪐 Night Sky Live Cam 24/7',
                         'actualStartTime': '2026-12-31T06:00:00Z', 'liveChatId': 'chat1'},
             'contentDetails': {'boundStreamId': 'main-stream', 'enableDvr': True, 'enableEmbed': True,
                                'recordFromStart': True, 'latencyPreference': 'normal',
                                'closedCaptionsType': 'closedCaptionsDisabled', 'projection': 'rectangular'}},
        ]
        self.videos = {
            'main-live': {'id': 'main-live', 'snippet': {
                'title': 'Jupiter Tonight 🪐 Night Sky Live Cam 24/7',
                'description': 'Keep looking up!\n', 'tags': ['sky'], 'categoryId': '28'},
                'status': {'privacyStatus': 'public'}},
        }
        self.next_ids = 1

    def broadcasts(self, **q):
        self.calls.append(('broadcasts', q))
        if 'id' in q:
            for b in self.broadcasts_active:
                if b['id'] == q['id']:
                    return [b]
            return []
        status = q.get('broadcastStatus')
        if status == 'active':
            return list(self.broadcasts_active)
        return []

    def call(self, method, path, body=None, **q):
        self.calls.append((method, path, q, body))
        if path == 'liveStreams' and method == 'GET':
            return {'items': list(self.streams)}
        if path == 'liveStreams' and method == 'POST':
            item = {'id': 'vert-stream', 'snippet': body['snippet'],
                    'cdn': {'ingestionInfo': {'ingestionAddress': 'rtmp://a.rtmp.youtube.com/live2',
                                              'streamName': 'VERTSECRET'}},
                    'status': {'streamStatus': 'inactive'}, 'contentDetails': body.get('contentDetails', {})}
            self.streams.append(item)
            return item
        if path == 'videos' and method == 'GET':
            vid = q.get('id')
            return {'items': [self.videos[vid]] if vid in self.videos else []}
        if path == 'videos' and method == 'PUT':
            vid = body['id']
            self.videos.setdefault(vid, {'id': vid, 'snippet': {}, 'status': {'privacyStatus': 'public'}})
            self.videos[vid]['snippet'].update(body['snippet'])
            return self.videos[vid]
        if path == 'liveBroadcasts' and method == 'POST':
            bid = f'new-{self.next_ids}'
            self.next_ids += 1
            item = {'id': bid, 'snippet': body['snippet'] | {'actualStartTime': '2026-12-31T20:00:00Z'},
                    'status': {'lifeCycleStatus': 'ready', 'privacyStatus': 'public'},
                    'contentDetails': body.get('contentDetails', {})}
            self.broadcasts_active.append(item)
            self.videos[bid] = {'id': bid, 'snippet': {'title': body['snippet']['title'],
                                                       'description': body['snippet']['description'],
                                                       'tags': [], 'categoryId': '28'},
                                'status': {'privacyStatus': 'public'}}
            return item
        if path == 'liveBroadcasts/bind':
            for b in self.broadcasts_active:
                if b['id'] == q.get('id'):
                    b['contentDetails']['boundStreamId'] = q.get('streamId')
            return {}
        if path == 'liveBroadcasts/transition':
            for b in self.broadcasts_active:
                if b['id'] == q.get('id'):
                    if q.get('broadcastStatus') == 'live':
                        b['status']['lifeCycleStatus'] = 'live'
                    elif q.get('broadcastStatus') == 'complete':
                        b['status']['lifeCycleStatus'] = 'complete'
                        self.broadcasts_active = [x for x in self.broadcasts_active if x['id'] != b['id']]
            return {}
        if path == 'liveChat/messages':
            return {}
        return {'items': []}


class LiveTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        live.STATE = Path(self.tmp.name) / 'state.json'
        live.DRY = False
        live.PAUSE = 0
        live.VERTICAL_KEYFILE = Path(self.tmp.name) / 'vertical-stream.env'
        live.VERTICAL_KEYFILE_FALLBACK = Path(self.tmp.name) / 'fallback.env'
        os.environ.pop('ONS_VERTICAL', None)
        os.environ['ONS_VERTICAL_ENABLE'] = str(Path(self.tmp.name) / 'vertical.enable')

    def tearDown(self):
        self.tmp.cleanup()

    def test_main_sending_ignores_vertical_stream(self):
        yt = FakeYT()
        yt.streams.append({'id': 'vert-stream', 'status': {'streamStatus': 'active'},
                           'snippet': {'title': 'Our Night Sky Vertical'}})
        yt.streams[0]['status']['streamStatus'] = 'inactive'
        s = {'stream': 'main-stream', 'vertical': {'stream': 'vert-stream'}}
        self.assertIsNone(live.sending(yt, s))

    def test_main_step_stays_live_when_vertical_disabled(self):
        yt = FakeYT()
        s = {'stream': 'main-stream', 'id': 'main-live', 'since': time.time() - 3600,
             'meta': {'title': 'Jupiter Tonight 🪐 Night Sky Live Cam 24/7', 'description': 'x',
                      'tags': [], 'categoryId': '28', 'settings': {}},
             'greeted': 'main-live'}
        with mock.patch.object(live, 'replays'):
            status = live.step(yt, s)
        self.assertTrue(status.startswith('live main-live'))
        self.assertFalse(live.vertical_on())

    def test_main_does_not_adopt_vertical_broadcast(self):
        yt = FakeYT()
        yt.broadcasts_active.append({
            'id': 'vert-live', 'status': {'lifeCycleStatus': 'live'},
            'snippet': {'title': 'Jupiter Tonight 🌠 Vertical Sky Cam | Our Night Sky',
                        'actualStartTime': '2026-12-31T07:00:00Z'},
            'contentDetails': {'boundStreamId': 'vert-stream'}})
        s = {'stream': 'main-stream', 'vertical': {'stream': 'vert-stream'},
             'since': time.time() - 3600,
             'meta': {'title': 'Jupiter Tonight 🪐 Night Sky Live Cam 24/7', 'description': 'x',
                      'tags': [], 'categoryId': '28', 'settings': {}},
             'greeted': 'main-live'}
        with mock.patch.object(live, 'replays'):
            status = live.step(yt, s)
        self.assertIn('main-live', status)
        self.assertNotIn('vert-live', status)

    def test_vertical_title_and_length(self):
        t = live.vertical_title('Jupiter Tonight 🪐 Night Sky Live Cam 24/7')
        self.assertEqual(t, 'Jupiter Tonight 🌠 Vertical Sky Cam | Our Night Sky')
        self.assertLessEqual(live.yt_len(t), 60)
        long = live.vertical_title('Moon Meets Jupiter Tonight 🌙 Night Sky Live Cam 24/7')
        self.assertLessEqual(live.yt_len(long), 60)
        self.assertTrue(long.endswith('Vertical Sky Cam | Our Night Sky'))
        self.assertNotIn('\u2014', t)

    def test_vertical_description_starts_with_main_watch_url(self):
        d = live.vertical_description('a2cghjaHTJI')
        self.assertTrue(d.startswith('https://www.youtube.com/watch?v=a2cghjaHTJI\n'))
        self.assertIn('https://www.youtube.com/@ournightskyus/live', d)
        self.assertIn('discord.gg/MkpgCucFbf', d)
        self.assertIn('ages 13+', d)
        self.assertIn('buymeacoffee.com/ournightsky', d)

    def test_switch_times_are_staggered(self):
        self.assertEqual(live.SWITCH_AT, ((1, 20), (5, 40), (14, 40)))
        self.assertEqual(live.VERTICAL_SWITCH_AT, ((0, 50), (5, 10), (14, 10)))
        self.assertTrue(set(live.SWITCH_AT).isdisjoint(live.VERTICAL_SWITCH_AT))
        for (vh, vm), (mh, mm) in zip(live.VERTICAL_SWITCH_AT, live.SWITCH_AT):
            self.assertLess(vh * 60 + vm, mh * 60 + mm)

    def test_vertical_opt_in_flag(self):
        self.assertFalse(live.vertical_on())
        Path(os.environ['ONS_VERTICAL_ENABLE']).write_text('1')
        self.assertTrue(live.vertical_on())

    def test_vertical_creates_stream_once_and_hides_key_from_status(self):
        Path(os.environ['ONS_VERTICAL_ENABLE']).write_text('1')
        yt = FakeYT()
        yt.streams.append({'id': 'vert-stream', 'status': {'streamStatus': 'inactive'},
                           'snippet': {'title': 'Our Night Sky Vertical'},
                           'cdn': {'ingestionInfo': {'ingestionAddress': 'rtmp://a.rtmp.youtube.com/live2',
                                                     'streamName': 'VERTSECRET'}}})
        s = {'meta': {'title': 'Jupiter Tonight 🪐 Night Sky Live Cam 24/7'}}
        status = live.vertical_step(yt, s)
        self.assertEqual(s['vertical']['stream'], 'vert-stream')
        self.assertNotIn('VERTSECRET', status)
        keyfile = live.VERTICAL_KEYFILE if live.VERTICAL_KEYFILE.exists() else live.VERTICAL_KEYFILE_FALLBACK
        self.assertTrue(keyfile.exists())
        text = keyfile.read_text()
        self.assertIn('YT_VERTICAL_KEY=VERTSECRET', text)
        posts = [c for c in yt.calls if c[0] == 'POST' and c[1] == 'liveStreams']
        self.assertEqual(posts, [])

    def test_vertical_rotation_when_due(self):
        yt = FakeYT()
        yt.streams.append({'id': 'vert-stream', 'status': {'streamStatus': 'active'},
                           'snippet': {'title': 'Our Night Sky Vertical'}})
        yt.broadcasts_active.append({
            'id': 'vert-live', 'status': {'lifeCycleStatus': 'live'},
            'snippet': {'title': 'Jupiter Tonight 🌠 Vertical Sky Cam | Our Night Sky',
                        'actualStartTime': '2026-12-29T10:00:00Z'},
            'contentDetails': {'boundStreamId': 'vert-stream'}})
        s = {'id': 'main-live', 'since': live.dt.datetime(2026, 12, 30, 14, 40, tzinfo=live.ET).timestamp(),
             'meta': {'title': 'Jupiter Tonight 🪐 Night Sky Live Cam 24/7'},
             'vertical': {'stream': 'vert-stream', 'id': 'vert-live',
                          'since': time.time() - 12 * 3600}}
        slot = live.dt.datetime(2026, 12, 31, 0, 55, tzinfo=live.ET).timestamp()
        with mock.patch.object(live.time, 'time', return_value=slot), \
             mock.patch.object(live, 'vertical_go_live', side_effect=lambda yt, vs, new: vs.update({'id': new, 'since': slot})):
            status = live.vertical_step(yt, s)
        self.assertEqual(status, 'started the next vertical broadcast')
        created = [c for c in yt.calls if c[0] == 'POST' and c[1] == 'liveBroadcasts']
        self.assertEqual(len(created), 1)
        body = created[0][3]
        self.assertEqual(body['status']['privacyStatus'], 'public')
        self.assertFalse(body['status']['selfDeclaredMadeForKids'])
        self.assertTrue(body['snippet']['description'].startswith('https://www.youtube.com/watch?v=main-live'))
        self.assertIn(live.LIVE_MAIN, body['snippet']['description'])
        self.assertLessEqual(live.yt_len(body['snippet']['title']), 60)

    def test_vertical_quiet_time_offset_from_main(self):
        # 12:50 AM Eastern is a vertical switch window; 1:20 AM is the main switch, not a vertical one.
        d = live.dt.datetime(2026, 12, 31, 0, 55, tzinfo=live.ET)
        since = d.timestamp() - 3 * 3600
        self.assertTrue(live.vertical_quiet_time(since, d.timestamp()))
        d2 = live.dt.datetime(2026, 12, 31, 1, 40, tzinfo=live.ET)
        self.assertFalse(live.vertical_quiet_time(since, d2.timestamp()))
        d3 = live.dt.datetime(2026, 12, 31, 1, 25, tzinfo=live.ET)
        self.assertTrue(live.quiet_time(since, d3.timestamp()))

    def _main_state(self, since):
        return {'id': 'main-live', 'since': since,
                'meta': {'title': 'Jupiter Tonight 🪐 Night Sky Live Cam 24/7'}}

    def test_do_not_start_vertical_after_main_outside_handoff(self):
        now = live.dt.datetime(2026, 12, 30, 20, 30, tzinfo=live.ET).timestamp()
        s = self._main_state(live.dt.datetime(2026, 12, 30, 14, 40, tzinfo=live.ET).timestamp())
        self.assertFalse(live.vertical_may_start(s, now))

    def test_may_start_vertical_in_handoff_before_main_switch(self):
        now = live.dt.datetime(2026, 12, 31, 0, 55, tzinfo=live.ET).timestamp()
        s = self._main_state(live.dt.datetime(2026, 12, 30, 14, 40, tzinfo=live.ET).timestamp())
        self.assertTrue(live.vertical_may_start(s, now))

    def test_do_not_start_vertical_after_main_already_switched(self):
        now = live.dt.datetime(2026, 12, 31, 1, 25, tzinfo=live.ET).timestamp()
        s = self._main_state(live.dt.datetime(2026, 12, 31, 1, 20, tzinfo=live.ET).timestamp())
        self.assertFalse(live.vertical_may_start(s, now))

    def test_yield_when_vertical_is_newer_outside_handoff(self):
        now = live.dt.datetime(2026, 12, 30, 20, 30, tzinfo=live.ET).timestamp()
        s = self._main_state(live.dt.datetime(2026, 12, 30, 14, 40, tzinfo=live.ET).timestamp())
        vs = {'since': live.dt.datetime(2026, 12, 30, 20, 0, tzinfo=live.ET).timestamp()}
        self.assertTrue(live.vertical_must_yield(vs, s, now))

    def test_keep_vertical_during_handoff_until_main_switches(self):
        now = live.dt.datetime(2026, 12, 31, 1, 0, tzinfo=live.ET).timestamp()
        s = self._main_state(live.dt.datetime(2026, 12, 30, 14, 40, tzinfo=live.ET).timestamp())
        vs = {'since': live.dt.datetime(2026, 12, 31, 0, 50, tzinfo=live.ET).timestamp()}
        self.assertFalse(live.vertical_must_yield(vs, s, now))

    def test_main_restart_makes_vertical_older_so_keep_it(self):
        now = live.dt.datetime(2026, 12, 31, 3, 0, tzinfo=live.ET).timestamp()
        s = self._main_state(live.dt.datetime(2026, 12, 31, 2, 50, tzinfo=live.ET).timestamp())
        vs = {'since': live.dt.datetime(2026, 12, 31, 0, 50, tzinfo=live.ET).timestamp()}
        self.assertFalse(live.vertical_must_yield(vs, s, now))
        self.assertFalse(live.vertical_may_start(s, now))

    def test_outage_recovery_does_not_restart_vertical_after_main(self):
        yt = FakeYT()
        yt.streams.append({'id': 'vert-stream', 'status': {'streamStatus': 'active'},
                           'snippet': {'title': 'Our Night Sky Vertical'}})
        now = live.dt.datetime(2026, 12, 30, 20, 30, tzinfo=live.ET).timestamp()
        s = self._main_state(live.dt.datetime(2026, 12, 30, 14, 40, tzinfo=live.ET).timestamp())
        s['vertical'] = {'stream': 'vert-stream', 'dark': 2}
        with mock.patch.object(live.time, 'time', return_value=now):
            status = live.vertical_step(yt, s)
        self.assertIn('waiting for the next handoff', status)
        self.assertFalse([c for c in yt.calls if c[0] == 'POST' and c[1] == 'liveBroadcasts'])

    def test_live_vertical_newer_than_main_is_ended(self):
        yt = FakeYT()
        yt.streams.append({'id': 'vert-stream', 'status': {'streamStatus': 'active'},
                           'snippet': {'title': 'Our Night Sky Vertical'}})
        yt.broadcasts_active.append({
            'id': 'vert-live', 'status': {'lifeCycleStatus': 'live'},
            'snippet': {'title': 'Jupiter Tonight 🌠 Vertical Sky Cam | Our Night Sky',
                        'actualStartTime': '2026-12-31T01:00:00Z'},
            'contentDetails': {'boundStreamId': 'vert-stream'}})
        now = live.dt.datetime(2026, 12, 30, 20, 30, tzinfo=live.ET).timestamp()
        s = self._main_state(live.dt.datetime(2026, 12, 30, 14, 40, tzinfo=live.ET).timestamp())
        s['vertical'] = {'stream': 'vert-stream'}
        with mock.patch.object(live.time, 'time', return_value=now):
            status = live.vertical_step(yt, s)
        self.assertIn('main show keeps /live', status)
        ends = [c for c in yt.calls if c[0] == 'POST' and c[1] == 'liveBroadcasts/transition'
                and c[2].get('broadcastStatus') == 'complete']
        self.assertEqual(len(ends), 1)
        self.assertFalse([c for c in yt.calls if c[0] == 'POST' and c[1] == 'liveBroadcasts'])


    # --- which broadcast is live, for the website and the app
    def _publish(self, s, http=None):
        live.LOCAL_JS = Path(self.tmp.name) / 'local.js'
        live.LOCAL_JS.write_text('window.ONS_LOCAL={samkey:"SECRETKEY"}')
        with mock.patch.object(live, 'http', http or mock.Mock(return_value=b'{}')) as h, mock.patch('builtins.print') as out:
            live.publish_live(s)
        return h, ' '.join(str(c) for c in out.call_args_list)

    def test_publish_sends_main_id_once_then_waits(self):
        s = {'id': 'main-live', 'status': 'live main-live, 1.0 h'}
        h, _ = self._publish(s)
        self.assertEqual(live.json.loads(h.call_args[0][2]), {'key': 'SECRETKEY', 'id': 'main-live'})
        self.assertFalse(self._publish(s)[0].called)
        s['id'] = 'main-next'
        self.assertTrue(self._publish(s)[0].called)

    def test_publish_only_when_live(self):
        for status in ('not live, and YouTube is receiving no video', 'problem: 500', 'sending but not live; checking once more', 'starting'):
            self.assertFalse(self._publish({'id': 'x', 'status': status})[0].called, status)

    def test_publish_failure_is_quiet_and_hides_key(self):
        s = {'id': 'main-live', 'status': 'live main-live, 1.0 h'}
        bad = mock.Mock(side_effect=live.ApiError(500, 'no details'))
        _, out = self._publish(s, bad)
        self.assertIn('could not publish', out)
        self.assertNotIn('SECRETKEY', out + str(s))
        self.assertEqual(self._publish(s, bad)[1], '')

    def _stuck(self, state, made=900, **snippet):
        yt = FakeYT()
        yt.broadcasts_active.append({'id': 'vert-next', 'status': {'lifeCycleStatus': state}, 'snippet': snippet, 'contentDetails': {}})
        s = {'id': 'main-live', 'vertical': {'next': 'vert-next', 'made': time.time() - made}}
        with mock.patch('builtins.print'):
            live.clear_stuck_vertical(yt, s)
        return [c for c in yt.calls if c[0] == 'DELETE'], s

    def test_stuck_vertical_is_removed(self):
        d, s = self._stuck('ready')
        self.assertEqual([c[2] for c in d], [{'id': 'vert-next'}])
        self.assertNotIn('next', s['vertical'])

    def test_stuck_cleanup_leaves_everything_else(self):
        self.assertFalse(self._stuck('ready', made=120)[0])
        for state in ('live', 'liveStarting', 'testing', 'complete'):
            self.assertFalse(self._stuck(state)[0], state)
        self.assertFalse(self._stuck('ready', actualStartTime='2026-12-31T06:00:00Z')[0])

    def test_stuck_cleanup_sets_backoff_so_vertical_does_not_recreate(self):
        now = live.dt.datetime(2026, 12, 31, 14, 22, tzinfo=live.ET).timestamp()
        yt = FakeYT()
        yt.broadcasts_active.append({'id': 'vert-next', 'status': {'lifeCycleStatus': 'ready'}, 'snippet': {}, 'contentDetails': {}})
        s = self._main_state(live.dt.datetime(2026, 12, 31, 5, 40, tzinfo=live.ET).timestamp())
        s['vertical'] = {'next': 'vert-next', 'made': now - 700, 'dark': 5}
        with mock.patch.object(live.time, 'time', return_value=now), mock.patch('builtins.print'):
            live.clear_stuck_vertical(yt, s)
            self.assertFalse(live.vertical_may_start(s, now))
        self.assertEqual([c[2] for c in yt.calls if c[0] == 'DELETE'], [{'id': 'vert-next'}])
        self.assertNotIn('next', s['vertical'])
        self.assertGreater(s['vertical']['backoff_until'], now)

    def test_failed_vertical_go_live_deletes_immediately_and_backs_off(self):
        now = live.dt.datetime(2026, 12, 31, 14, 12, tzinfo=live.ET).timestamp()
        yt = FakeYT()
        yt.broadcasts_active.append({'id': 'vert-stuck', 'status': {'lifeCycleStatus': 'ready'}, 'snippet': {}, 'contentDetails': {}})
        orig_call = yt.call
        def fail_transition(method, path, **kw):
            if path == 'liveBroadcasts/transition':
                raise live.ApiError(403, 'invalidTransition')
            return orig_call(method, path, **kw)
        yt.call = fail_transition
        s = self._main_state(live.dt.datetime(2026, 12, 31, 5, 40, tzinfo=live.ET).timestamp())
        vs = s['vertical'] = {'next': 'vert-stuck', 'made': now, 'dark': 3, 'linked_main': 'main-live'}
        with mock.patch.object(live.time, 'time', return_value=now), mock.patch.object(live.time, 'sleep'), mock.patch('builtins.print'):
            with self.assertRaises(RuntimeError):
                live.vertical_go_live(yt, vs, 'vert-stuck')
            self.assertFalse(live.vertical_may_start(s, now))
        self.assertEqual([c[2] for c in yt.calls if c[0] == 'DELETE'], [{'id': 'vert-stuck'}])
        self.assertNotIn('next', vs)
        self.assertEqual(vs['dark'], 0)


class OvernightRefreshTests(unittest.TestCase):
    """Greg, 2027-01-02: the daily live title and thumbnail change happens at the 1:20 AM ET switch."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        live.NEXT_DIR = self.dir
        live.STATE = self.dir / 'state.json'
        self.pic = b'\xff\xd8' + b'x' * 6000

    def tearDown(self):
        self.tmp.cleanup()

    def plan(self, day, title, thumb=True):
        if thumb:
            (self.dir / f'{day}.jpg').write_bytes(self.pic)
        (self.dir / 'plan.json').write_text(__import__('json').dumps({day: {'title': title, 'thumb': f'{day}.jpg'}}))

    def at(self, *a):
        return live.dt.datetime(*a, tzinfo=live.ET).timestamp()

    def test_nothing_before_120_am(self):
        self.plan('2027-01-03', 'Venus Before Dawn Tonight 🌅 Night Sky Live Cam 24/7')
        self.assertIsNone(live.prepared_live({}, self.at(2027, 1, 3, 1, 19)))
        self.assertIsNotNone(live.prepared_live({}, self.at(2027, 1, 3, 1, 20)))

    def test_once_per_date_then_copy(self):
        self.plan('2027-01-03', 'Venus Before Dawn Tonight 🌅 Night Sky Live Cam 24/7')
        got = live.prepared_live({}, self.at(2027, 1, 3, 1, 20))
        self.assertEqual(got['title'], 'Venus Before Dawn Tonight 🌅 Night Sky Live Cam 24/7')
        self.assertEqual(got['thumb'], self.pic)
        self.assertIsNone(live.prepared_live({'daily_refresh': '2027-01-03'}, self.at(2027, 1, 3, 14, 40)))

    def test_missed_switch_catches_up_at_540(self):
        self.plan('2027-01-03', 'Venus Before Dawn Tonight 🌅 Night Sky Live Cam 24/7')
        self.assertIsNotNone(live.prepared_live({}, self.at(2027, 1, 3, 5, 40)))

    def test_missing_plan_copies(self):
        self.assertIsNone(live.prepared_live({}, self.at(2027, 1, 5, 1, 20)))

    def test_bad_title_keeps_thumbnail(self):
        self.plan('2027-01-05', 'A very long title that is not the short live form at all and keeps going')
        got = live.prepared_live({}, self.at(2027, 1, 5, 1, 20))
        self.assertEqual(got['title'], '')
        self.assertEqual(got['thumb'], self.pic)

    def test_new_year_wording_rejected_after_jan_1(self):
        self.plan('2027-01-02', "New Year's Night Tonight 🎆 Night Sky Live Cam 24/7")
        got = live.prepared_live({}, self.at(2027, 1, 2, 1, 20))
        self.assertEqual(got['title'], '')

    def test_quadrantid_override_still_wins_at_240_pm(self):
        title = 'Venus Before Dawn Tonight 🌅 Night Sky Live Cam 24/7'
        self.assertEqual(live.scheduled_live_title(title, self.at(2027, 1, 3, 14, 40)), live.QUAD_LIVE_TITLE)
        self.assertEqual(live.scheduled_live_title(title, self.at(2027, 1, 3, 1, 20)), title)



if __name__ == '__main__':
    unittest.main()
