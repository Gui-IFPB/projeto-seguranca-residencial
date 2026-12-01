def evaluate_event(classification: str, signals: list[str]) -> tuple[str, list[str], str]:
    is_low_risk = classification in {"animal_ou_folhagem", "animal_or_foliage"}
    confirmed = len(set(signals)) >= 2 and not is_low_risk

    if confirmed:
        return (
            "dissuadir_e_notificar",
            ["luz", "sirene_temporizada", "tts", "notificacao"],
            "nao_integrada_no_prototipo",
        )

    return "registrar_e_monitorar", ["registrar"], "nao_aplicavel"
