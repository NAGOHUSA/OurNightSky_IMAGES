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

    def test_vertical_description_starts_with_main_live_link(self):
        d = live.vertical_description()
        self.assertTrue(d.startswith('https://www.youtube.com/@ournightskyus/live'))
        self.assertIn('discord.gg/MkpgCucFbf', d)
        self.assertIn('ages 13+', d)
        self.assertIn('buymeacoffee.com/ournightsky', d)

    def test_switch_times_are_staggered(self):
        self.assertEqual(live.SWITCH_AT, ((1, 20), (5, 40), (14, 40)))
        self.assertEqual(live.VERTICAL_SWITCH_AT, ((1, 50), (6, 10), (15, 10)))
        self.assertTrue(set(live.SWITCH_AT).isdisjoint(live.VERTICAL_SWITCH_AT))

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
        s = {'meta': {'title': 'Jupiter Tonight 🪐 Night Sky Live Cam 24/7'},
             'vertical': {'stream': 'vert-stream', 'id': 'vert-live',
                          'since': time.time() - 12 * 3600}}
        with mock.patch.object(live, 'vertical_go_live', side_effect=lambda yt, vs, new: vs.update({'id': new})):
            status = live.vertical_step(yt, s)
        self.assertEqual(status, 'started the next vertical broadcast')
        created = [c for c in yt.calls if c[0] == 'POST' and c[1] == 'liveBroadcasts']
        self.assertEqual(len(created), 1)
        body = created[0][3]
        self.assertEqual(body['status']['privacyStatus'], 'public')
        self.assertFalse(body['status']['selfDeclaredMadeForKids'])
        self.assertTrue(body['snippet']['description'].startswith(live.LIVE_MAIN))
        self.assertLessEqual(live.yt_len(body['snippet']['title']), 60)

    def test_vertical_quiet_time_offset_from_main(self):
        # 1:50 AM Eastern is a vertical switch window; 1:20 AM is not.
        since = time.time() - 3 * 3600
        d = live.dt.datetime(2026, 12, 31, 1, 55, tzinfo=live.ET)
        self.assertTrue(live.vertical_quiet_time(since, d.timestamp()))
        d2 = live.dt.datetime(2026, 12, 31, 1, 25, tzinfo=live.ET)
        self.assertFalse(live.vertical_quiet_time(since, d2.timestamp()))
        self.assertTrue(live.quiet_time(since, d2.timestamp()))


if __name__ == '__main__':
    unittest.main()
