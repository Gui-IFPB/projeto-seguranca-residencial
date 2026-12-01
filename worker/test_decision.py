import unittest

from decision import evaluate_event


class EventDecisionTests(unittest.TestCase):
    def test_animal_or_foliage_is_logged_without_alarm(self):
        decision, actions, notification_status = evaluate_event(
            "animal_ou_folhagem", ["pir_jardim"]
        )

        self.assertEqual(decision, "registrar_e_monitorar")
        self.assertEqual(actions, ["registrar"])
        self.assertEqual(notification_status, "nao_aplicavel")

    def test_low_risk_event_never_alarms_even_with_multiple_signals(self):
        decision, actions, _ = evaluate_event(
            "animal_ou_folhagem", ["pir_jardim", "camera_jardim"]
        )

        self.assertEqual(decision, "registrar_e_monitorar")
        self.assertEqual(actions, ["registrar"])

    def test_two_distinct_signals_produce_an_action_intent(self):
        decision, actions, notification_status = evaluate_event(
            "suspeito", ["contato_portao", "pir_acesso"]
        )

        self.assertEqual(decision, "dissuadir_e_notificar")
        self.assertEqual(
            actions, ["luz", "sirene_temporizada", "tts", "notificacao"]
        )
        self.assertEqual(notification_status, "nao_integrada_no_prototipo")

    def test_duplicate_signal_does_not_count_as_two_signals(self):
        decision, actions, _ = evaluate_event(
            "suspeito", ["contato_portao", "contato_portao"]
        )

        self.assertEqual(decision, "registrar_e_monitorar")
        self.assertEqual(actions, ["registrar"])

    def test_single_signal_does_not_trigger_alarm(self):
        decision, actions, _ = evaluate_event("suspeito", ["pir_acesso"])

        self.assertEqual(decision, "registrar_e_monitorar")
        self.assertEqual(actions, ["registrar"])


if __name__ == "__main__":
    unittest.main()
