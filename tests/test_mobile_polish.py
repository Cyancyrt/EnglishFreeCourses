import unittest
from englishpro.lesson_layout import LAYOUTS
from englishpro.lesson_plus import GUIDES,guide
from englishpro.vocab_guide import notes

class MobilePolish(unittest.TestCase):
    def test_every_original_lesson_has_three_specific_pairs(self):
        self.assertEqual(set(GUIDES),set(LAYOUTS))
        for ident,g in GUIDES.items():
            result=guide({'id':ident,'kind':'lesson','payload':{'title':g['title'],'body':g['body']}},'preview')
            self.assertEqual(len(result['layout']),3,ident)
            self.assertEqual(len({p['label'] for p in result['layout']}),3,ident)
            self.assertTrue(all(p['label'] and p['value'] for p in result['layout']))
            self.assertEqual(result['rule'],g['rule'])
    def test_added_senses_separate(self):
        self.assertEqual(len(notes('charge')),3)
        self.assertEqual({x['pos'] for x in notes('book')},{'n','v'})
        self.assertEqual(notes('except')[0]['pos'],'prep')
        self.assertEqual(len(notes('subject')),2)
        self.assertEqual(len(notes('object')),3)
        self.assertEqual(notes('unlisted-nonsense-word'),[])
