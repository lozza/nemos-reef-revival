"""Repair the three artwork layers without resetting a reef or paying rewards."""
import copy
from pathlib import Path
import sys
import unittest
import json
import tempfile
import zipfile
import struct
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'server'))
from actions import Prototypes, Reef, BUILT
from test_server_runtime import make_apk
import nemo_server


class AnemoneTests(unittest.TestCase):
    def setUp(self):
        self.reef = Reef(Prototypes({'housePrototypeList': [
            {'id': pid, 'type': 'ET_SPEC_HOUSE'} for pid in
            ('spec_house_nemo', 'spec_house_nemo_2', 'spec_house_nemo_3')]}))
        self.world = {'nextEntityId': 50, 'houses': [
            {'id': 10, 'prototypeId': 'spec_house_nemo', 'state': BUILT,
             'position': {'x': 75, 'z': 76, 'transform': 1}}],
            'status': {'hardMoney': 11}, 'quests': [{'id': 7}], 'messages': []}

    def test_missing_layers_restored_at_base_position_once_without_rewards(self):
        untouched = copy.deepcopy({k: self.world[k] for k in ('status', 'quests', 'messages')})
        for _ in range(3):
            self.reef.restore_anemone(self.world)
        self.assertEqual(len(self.world['houses']), 3)
        self.assertEqual(len({e['id'] for e in self.world['houses']}), 3)
        for house in self.world['houses']:
            self.assertEqual(house['position'], {'x': 75, 'z': 76, 'transform': 1})
            self.assertEqual(house['state'], BUILT)
        self.assertEqual({k: self.world[k] for k in untouched}, untouched)

    def test_existing_layer_and_custom_position_are_preserved(self):
        existing = {'id': 12, 'prototypeId': 'spec_house_nemo_2',
                    'position': {'x': 20, 'z': 30, 'transform': 0}, 'state': BUILT}
        self.world['houses'].append(copy.deepcopy(existing))
        self.reef.restore_anemone(self.world)
        self.assertEqual(self.world['houses'][1], existing)
        self.assertEqual(len(self.world['houses']), 3)

    def test_no_base_or_unknown_prototypes_leave_save_unchanged(self):
        self.world['houses'] = []
        before = copy.deepcopy(self.world)
        self.reef.restore_anemone(self.world)
        self.assertEqual(self.world, before)
        self.reef.protos = Prototypes({})
        self.reef.restore_anemone(self.world)
        self.assertEqual(self.world, before)

    def test_new_and_existing_reefs_receive_layers_through_real_startgame(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            apk = folder / 'fixture.apk'
            make_apk(apk)
            ids = ('spec_house_nemo', 'spec_house_nemo_2', 'spec_house_nemo_3')
            with zipfile.ZipFile(apk, 'a') as archive:
                for pid in ids:
                    key = 'assets/prototypes/' + pid + '.ipro'
                    if key not in archive.namelist():
                        value = b'ET_SPEC_HOUSE'
                        archive.writestr(key, b'\0\x04type\0\x01\x03' + struct.pack('>H', len(value)) + value)
            args = SimpleNamespace(apk=str(apk), data=str(folder / 'data'), no_story=True,
                                   worlddef=None, economy='classic', reset_all=False, reset_worlds=False, event=[])
            scene = [{'ipro': pid + '.ipro', 'x': 75, 'z': 76, 'mirror': False} for pid in ids]
            with patch('iscn.entities', return_value=scene):
                game = nemo_server.Game(args)
            try:
                uid = game.store.create_user('anemone-test', 'AnemoneTest')['uid']
                world = game.user_world(uid)
                self.assertTrue(set(ids) <= {e['prototypeId'] for e in world['houses']})
                world['houses'] = [e for e in world['houses'] if e['prototypeId'] == ids[0]]
                base = copy.deepcopy(world['houses'][0])
                game.store.save_world(uid, world)
                for _ in range(2):
                    raw, _ = game.game('startgame', {'uid': uid, 'json': json.dumps({'uid': uid})})
                    houses = json.loads(raw)['houses']
                    self.assertEqual({e['prototypeId'] for e in houses}, set(ids))
                    self.assertEqual(len(houses), 3)
                    self.assertEqual(next(e for e in houses if e['prototypeId'] == ids[0]), base)
            finally:
                game.store.db.close()
