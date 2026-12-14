"""The story ending must wait for a completed round, not an individual fish."""
import copy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'server'))
import quests
import actions
import nemo_server
import worlddef


class HideAndSeekTests(unittest.TestCase):
    def world(self):
        return {'quests': [], 'finishedTutorialQuests': ['squirt_quest_02'],
                'nextQuestId': 1, 'messages': [], 'status': {'level': 7},
                'storyVersion': quests.Story.VERSION,
                'corals': [{'id': 42, 'prototypeId': 'coral_fan'}]}

    def test_story_and_round_use_different_native_events_in_every_edition(self):
        for mode in ('classic', 'revival'):
            for kids in (False, True):
                with self.subTest(mode=mode, kids=kids):
                    story = quests.Story(kids=kids, economy_mode=mode)
                    task = story.quest_prototype(story.quests['squirt_quest_03'])['endConditionList'][0]
                    self.assertEqual(task['conditionDefinitionId'], 'CID_MINIGAME_FINISHED_COUNT')
                    self.assertEqual(task['parameterValueList'],
                                     [{'index': 1, 'value': 'questGame_Squirt'},
                                      {'index': 2, 'value': '1'}])
                    for qid in ('minigame_squirt_tutorial', 'minigame_squirt'):
                        self.assertEqual(story.quests[qid]['tasks'][0]['cid'], 'CID_MINIGAME')
                    self.assertEqual(story.quests['time_event_bruce']['tasks'][0]['params'][0],
                                     'questGame_Bruce')

    def test_pending_story_survives_reload_and_success_pays_once(self):
        story, world, paid = quests.Story(economy_mode='revival'), self.world(), []
        story.open(world, 'squirt_quest_03', push=False)
        entry = world['quests'][0]
        entry['tasks'][0]['progress'] = {'count': 1, 'counter': 1, 'state': 1}
        plants = copy.deepcopy(world['corals'])
        story.migrate(world)
        self.assertEqual(entry['tasks'][0]['progress']['counter'], 1)
        report = {'id': entry['id'], 'tid': 1, 'finished': True}
        finish = lambda q, r: paid.append((q['id'], r))
        self.assertTrue(story.task_state(world, report, finish)['questFinished'])
        self.assertFalse(story.task_state(world, report, finish)['questFinished'])
        self.assertEqual(len(paid), 1)
        self.assertEqual(paid[0], ('squirt_quest_03', story.quests['squirt_quest_03']['reward']))
        self.assertEqual(world['corals'], plants)

    def test_previously_completed_story_is_not_reopened_or_rewarded_again(self):
        story, world = quests.Story(), self.world()
        world['finishedTutorialQuests'].append('squirt_quest_03')
        story.migrate(world)
        story.catch_up(world)
        self.assertNotIn('squirt_quest_03', [q['prototypeId'] for q in world['quests']])
        self.assertIn('squirt_quest_03', world['finishedTutorialQuests'])

    def round_fixture(self):
        game = nemo_server.Game.__new__(nemo_server.Game)
        game.story = quests.Story()
        game.reef = actions.Reef.__new__(actions.Reef)
        game.windows_squirt_recovery = lambda: True
        world = self.world()
        for qid in ('minigame_squirt', 'squirt_quest_03', 'time_event_bruce'):
            game.story.open(world, qid, push=False)
        round_entry = world['quests'][0]
        round_entry['state'] = quests.RUNNING
        round_entry['tasks'][0]['progress'] = {'counter': 1, 'state': 1}
        return game, world, round_entry

    def test_old_failed_round_recovers_without_changing_other_quests(self):
        game, world, round_entry = self.round_fixture()
        world['status'].update(squirtStarted=1000, lastSquirt=2000)
        rest = copy.deepcopy(world['quests'][1:])
        game.recover_squirt_round(world, 3000)
        game.recover_squirt_round(world, 4000)
        self.assertEqual(round_entry['state'], quests.OFFERED)
        self.assertEqual(round_entry['tasks'], [{'tid': 1, 'progress': {}}])
        self.assertEqual(world['quests'][1:], rest)
        self.assertEqual(world['status']['lastSquirt'], 2000)
        self.assertEqual(world['status']['squirtStarted'], 0)

    def test_active_round_survives_and_abandoned_round_is_recovered(self):
        game, world, round_entry = self.round_fixture()
        world['status']['squirtStarted'] = 2000
        active = copy.deepcopy(round_entry)
        game.recover_squirt_round(world, 4000)
        self.assertEqual(round_entry, active)
        game.recover_squirt_round(world, 2000 + worlddef.SQUIRT_INTERVAL * 1000)
        self.assertEqual(round_entry['state'], quests.OFFERED)

    def test_failure_and_late_replays_do_not_restart_a_round_or_extend_cooldown(self):
        game, world, round_entry = self.round_fixture()
        world['status']['squirtStarted'] = 1000
        with patch('nemo_server.now_ms', return_value=2000):
            self.assertEqual(game.reaction(world, {'action': 'squirtFailed'})['resultCode'], 200)
        self.assertEqual(round_entry['state'], quests.OFFERED)
        with patch('nemo_server.now_ms', return_value=3000):
            game.reaction(world, {'action': 'squirtFailed'})
            result = game.reaction(world, {'action': 'questTaskSetState', 'data': {
                'id': round_entry['id'], 'tid': 1, 'finished': True}})
            self.assertEqual(result['data'], {'questFinished': False})
            self.assertEqual(world['status']['lastSquirt'], 2000)
            game.reaction(world, {'action': 'questStart', 'data': {'id': round_entry['id']}})
        self.assertEqual(round_entry['state'], quests.RUNNING)
        self.assertEqual(world['status']['squirtStarted'], 3000)


if __name__ == '__main__':
    unittest.main()
