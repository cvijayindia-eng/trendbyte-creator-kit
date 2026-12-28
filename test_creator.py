import unittest
from creator import plan,srt,render
class CreatorTests(unittest.TestCase):
    def test_tamil(self):
        d=plan("திட்ட மேலாண்மை","ta","மாணவர்கள்")
        self.assertEqual(len(d["beats"]),5)
        self.assertFalse(d["approved"])
        self.assertIn("00:00:24,000 --> 00:00:30,000",srt(d))
    def test_english(self):
        self.assertEqual(plan("Planning","en","Freelancers")["source"],"offline planning template")
    def test_empty(self):
        with self.assertRaises(ValueError): plan(" ","ta","learners")
    def test_rights(self):
        with self.assertRaises(ValueError): render("test.mp4","out.mp4",30,False)
    def test_duration(self):
        with self.assertRaises(ValueError): render("test.mp4","out.mp4",61,True)
if __name__=="__main__": unittest.main()
