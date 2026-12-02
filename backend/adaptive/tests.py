from django.test import SimpleTestCase

from .sm2 import EF_MIN, EF_START, SM2State, review


class SM2Tests(SimpleTestCase):
    def test_startzustand(self):
        self.assertEqual(SM2State(), SM2State(easiness=2.5, interval=0, repetitions=0))

    def test_intervalle_1_6_dann_mal_ef(self):
        s1 = review(SM2State(), 4)
        self.assertEqual((s1.interval, s1.repetitions), (1, 1))
        s2 = review(s1, 4)
        self.assertEqual((s2.interval, s2.repetitions), (6, 2))
        s3 = review(s2, 4)
        # q = 4 lässt EF unverändert (2,5): 6 * 2,5 = 15
        self.assertEqual((s3.interval, s3.repetitions), (15, 3))
        self.assertEqual(s3.easiness, EF_START)

    def test_ef_formel(self):
        # q = 5: +0,1 / q = 3: -0,14 / q = 0: -0,8
        self.assertAlmostEqual(review(SM2State(), 5).easiness, 2.6)
        self.assertAlmostEqual(review(SM2State(), 3).easiness, 2.36)
        self.assertAlmostEqual(review(SM2State(), 0).easiness, 1.7)

    def test_unter_3_beginnt_von_vorne(self):
        state = SM2State(easiness=2.5, interval=15, repetitions=3)
        new = review(state, 2)
        self.assertEqual((new.interval, new.repetitions), (1, 0))
        # EF wird trotzdem angepasst (VFA: nach jeder Bewertung).
        self.assertAlmostEqual(new.easiness, 2.18)

    def test_ef_untergrenze(self):
        state = SM2State(easiness=1.4)
        self.assertEqual(review(state, 0).easiness, EF_MIN)

    def test_intervall_wird_aufgerundet(self):
        state = SM2State(easiness=2.36, interval=6, repetitions=2)
        # EF nach q = 3: 2,22 -> 6 * 2,22 = 13,32 -> 14 Tage
        self.assertEqual(review(state, 3).interval, 14)

    def test_ungueltige_bewertung(self):
        for q in (-1, 6, 2.5, None):
            with self.assertRaises(ValueError):
                review(SM2State(), q)

    def test_params_hin_und_zurueck(self):
        state = SM2State(easiness=2.1, interval=6, repetitions=2)
        self.assertEqual(SM2State.from_params(state.to_params()), state)
        self.assertEqual(SM2State.from_params({}), SM2State())
