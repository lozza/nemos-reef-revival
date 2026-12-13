"""The story ending must wait for a completed round, not an individual fish."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'server'))
import quests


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


if __name__ == '__main__':
    unittest.main()
