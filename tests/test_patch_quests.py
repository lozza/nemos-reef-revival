"""Consumed plants remain evidence for Patch tutorials; reopening never pays twice."""
import copy
from contextlib import ExitStack
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'server'))
import actions
import nemo_server
import quests
import worlddef
from test_server_runtime import make_apk


class PatchQuestTests(unittest.TestCase):
    def setUp(self):
        self.story = quests.Story(economy_mode='revival')
        self.protos = actions.Prototypes({
            'patchList': [{'id': p, 'type': 'ET_PATCH', 'graphicalId': 'spec_house_patch',
                           'maxPlants': 4} for p in ('spec_house_patch', 'patch_tutorial_01', 'patch_tutorial_02')],
            'coralPrototypeList': [
                {'id': 'coral_fan', 'type': 'ET_CORAL', 'growingCycles': 3},
                {'id': 'coral_other', 'type': 'ET_CORAL', 'growingCycles': 3}]})
        self.world = {'quests': [], 'finishedTutorialQuests': [], 'nextQuestId': 1,
                      'messages': [], 'status': {'level': 13}, 'corals': [], 'patches': []}
        self.paid = []

    def recover(self):
        self.story.recover_patch_tasks(self.world, self.protos,
                                       lambda q, r: self.paid.append(q['id']))

    def filled(self, count=4, plant='coral_fan', prototype='spec_house_patch'):
        entity = {'id': 10, 'prototypeId': prototype, 'plantPrototypeId': plant,
                  'plantCount': count, 'state': actions.PRODUCING,
                  'producingInterval': {'start': 1, 'finish': 1000}}
        self.world['patches'].append(entity)
        return entity

    def test_full_patch_recovers_both_tutorials_and_keeps_every_entity(self):
        self.story.open(self.world, 'patch_tutorial_01', push=False)
        entity = self.filled()
        before = copy.deepcopy(entity)
        self.recover()
        self.assertEqual(self.paid, ['patch_tutorial_01', 'patch_tutorial_02'])
        self.assertEqual(entity, before)
        for _ in range(3):
            self.recover()
        self.assertEqual(self.paid, ['patch_tutorial_01', 'patch_tutorial_02'])
        self.assertTrue({'patch_tutorial_01', 'patch_tutorial_02'} <= set(self.world['finishedTutorialQuests']))

    def test_partial_patch_is_lower_bound_and_repeated_logins_do_not_increment(self):
        self.story.open(self.world, 'patch_tutorial_02', push=False)
        self.filled(count=2)
        for _ in range(3):
            self.recover()
            task = self.world['quests'][0]['tasks'][0]
            self.assertEqual(task['progress']['counter'], 2)
            self.assertFalse(task.get('finished'))
        self.assertEqual(self.paid, [])
        task['progress']['counter'] = 1  # previously reported progress must not regress
        self.recover()
        self.assertEqual(task['progress']['counter'], 1)

    def test_wrong_plant_empty_unknown_and_offered_patches_cannot_finish_task(self):
        self.story.open(self.world, 'patch_tutorial_02', push=False)
        self.filled(plant='coral_other')
        self.filled(count=0)
        self.filled(prototype='unknown_patch')
        self.recover()
        self.assertEqual(self.world['quests'][0]['tasks'][0]['progress'], {})
        self.assertEqual(self.paid, [])
        self.filled()
        self.world['quests'][0]['state'] = quests.OFFERED
        self.recover()
        self.assertEqual(self.paid, [])

    def test_partial_patch_and_two_remaining_grown_fans_satisfy_first_tutorial(self):
        self.story.open(self.world, 'patch_tutorial_01', push=False)
        self.filled(count=2, prototype='patch_tutorial_01')
        self.world['corals'] = [{'id': n, 'prototypeId': 'coral_fan',
                                 'state': actions.READY, 'growingCycle': 3} for n in (1, 2)]
        self.recover()
        self.assertEqual(self.paid, ['patch_tutorial_01'])
        second = next(q for q in self.world['quests'] if q['prototypeId'] == 'patch_tutorial_02')
        self.assertEqual(second['tasks'][0]['progress']['counter'], 2)

    def test_consumed_count_is_capped_and_duplicate_patch_ids_do_not_inflate_it(self):
        self.story.open(self.world, 'patch_tutorial_02', push=False)
        self.filled(count=1)
        self.world['patches'].append(copy.deepcopy(self.world['patches'][0]))
        self.recover()
        self.assertEqual(self.world['quests'][0]['tasks'][0]['progress']['counter'], 3)

    def test_stale_repeated_mixed_immature_or_full_placements_do_not_change_save(self):
        reef = actions.Reef(self.protos)
        entity = self.filled(count=0)
        plant = {'id': 1, 'prototypeId': 'coral_fan', 'state': actions.READY, 'growingCycle': 3}
        self.world['corals'].append(plant)
        response = reef.apply(self.world, {'action': 'placeEntityInPatch', 'data': {'id': 1, 'patchId': 10}}, 100)
        self.assertEqual(response['resultCode'], 200)
        for variation in ('repeated', 'mixed', 'immature', 'full', 'missing-patch'):
            with self.subTest(variation=variation):
                world = copy.deepcopy(self.world)
                data = {'id': 1, 'patchId': 10}
                if variation != 'repeated':
                    world['corals'].append(dict(plant))
                if variation == 'mixed':
                    world['corals'][0]['prototypeId'] = 'coral_other'
                if variation == 'immature':
                    world['corals'][0]['state'] = actions.WAITING_FEED
                if variation == 'full':
                    world['patches'][0]['plantCount'] = 4
                if variation == 'missing-patch':
                    data['patchId'] = 999
                before = copy.deepcopy(world)
                self.assertEqual(reef.apply(world, {'action': 'placeEntityInPatch', 'data': data}, 200)['resultCode'], 409)
                self.assertEqual(world, before)

    def test_real_startgame_recovers_saved_patch_for_android_and_desktop_once(self):
        with tempfile.TemporaryDirectory() as folder, ExitStack() as resources:
            folder = Path(folder)
            apk = folder / 'fixture.apk'
            make_apk(apk)
            args = SimpleNamespace(apk=str(apk), data=str(folder / 'data'), no_story=False,
                                   worlddef=None, economy='revival', reset_all=False, reset_worlds=False, event=[])
            prototypes = [(pid, dict(attrs, type='ET_PATCH') if pid == 'spec_house_patch' else attrs)
                          for pid, attrs in worlddef.read_prototypes(str(apk))]
            with patch('worlddef.read_prototypes', return_value=prototypes):
                game = nemo_server.Game(args)
            resources.callback(game.store.db.close)
            uid = game.store.create_user('patch-test', 'PatchTest')['uid']
            self.world = game.user_world(uid)
            self.world['status']['level'] = 13
            self.world['quests'] = []
            self.world['finishedTutorialQuests'] = ['story_quest_16']
            self.world['levelGifts'] = 1
            game.story.open(self.world, 'patch_tutorial_02', push=False)
            entity = self.filled()
            entity['state'] = actions.READY
            entity['progressionEconomyVersion'] = 'revival-progression-1'
            game.store.save_world(uid, self.world)
            original = copy.deepcopy(self.world['patches'])
            before = self.world['status']['hardMoney']
            for desktop in (False, True, False):
                raw, _ = game.game('startgame', {'uid': uid, '_exchange_client': desktop,
                    'json': json.dumps({'uid': uid})})
                response = json.loads(raw)
                self.assertNotIn('patch_tutorial_02', [q['prototypeId'] for q in response['quests']])
                saved = game.store.world(uid)
                self.assertEqual(saved['patches'], original)
                self.assertIn('patch_tutorial_02', saved['finishedTutorialQuests'])
                expected = game.story.quests['patch_tutorial_02']['reward'].get('hardMoney', 0)
                self.assertEqual(saved['status']['hardMoney'], before + expected)


if __name__ == '__main__':
    unittest.main()
