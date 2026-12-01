import json
import logging
import os
import time
import uuid
from datetime import datetime, timezone

import mysql.connector
import paho.mqtt.client as mqtt

from decision import evaluate_event

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

MQTT_HOST = os.environ.get("MQTT_HOST", "mosquitto")
MQTT_PORT = int(os.environ.get("MQTT_PORT", "1883"))
DB_CONFIG = {
    "host": os.environ.get("MYSQL_HOST", "db"),
    "database": os.environ.get("MYSQL_DATABASE", "seguranca"),
    "user": os.environ.get("MYSQL_USER", "demo"),
    "password": os.environ["MYSQL_PASSWORD"],
    "connection_timeout": 5,
}


def connect_database():
    for attempt in range(1, 4):
        try:
            connection = mysql.connector.connect(**DB_CONFIG)
            logging.info("Conexao com MySQL estabelecida.")
            return connection
        except mysql.connector.Error:
            logging.exception("MySQL indisponivel; tentativa %s de 3.", attempt)
            if attempt < 3:
                time.sleep(3)
    raise mysql.connector.Error("MySQL indisponivel apos tres tentativas.")


def normalize_timestamp(value):
    if not value:
        return datetime.now(timezone.utc).replace(tzinfo=None)
    parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc).replace(tzinfo=None)


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        logging.error("Conexao MQTT recusada: %s", reason_code)
        return
    logging.info("Conectado ao broker MQTT.")
    client.subscribe("casa/eventos", qos=1)


def on_message(client, userdata, message):
    try:
        event = json.loads(message.payload.decode("utf-8"))
        if not isinstance(event, dict):
            raise ValueError("O evento MQTT precisa ser um objeto JSON.")

        event_id = str(event.get("event_id") or uuid.uuid4())
        device_id = str(event.get("device_id") or "sensor_sem_id")[:64]
        zone = str(event.get("zone") or "zona_nao_informada")[:64]
        classification = str(event.get("classification") or "nao_classificado")[:64]
        occurred_at = normalize_timestamp(event.get("occurred_at"))
        signals = event.get("signals", [])
        if not isinstance(signals, list) or not all(isinstance(item, str) for item in signals):
            raise ValueError("O campo signals deve ser uma lista de textos.")

        decision, actions, notification_status = evaluate_event(classification, signals)
        confirmed = decision == "dissuadir_e_notificar"
        media_ref = event.get("media_ref")
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
        logging.exception("Evento MQTT invalido; mensagem descartada.")
        client.ack(message.mid, message.qos)
        return

    try:
        connection = connect_database()
        try:
            with connection.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT IGNORE INTO events
                        (event_id, occurred_at, device_id, zone, classification,
                         signals, decision, actions, media_ref, notification_status)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        event_id,
                        occurred_at,
                        device_id,
                        zone,
                        classification,
                        json.dumps(signals, ensure_ascii=False),
                        decision,
                        json.dumps(actions, ensure_ascii=False),
                        str(media_ref)[:255] if media_ref else None,
                        notification_status,
                    ),
                )
                is_new_event = cursor.rowcount == 1
            connection.commit()
        finally:
            connection.close()
    except mysql.connector.Error:
        logging.exception("Evento nao persistido; sera recebido novamente apos reconexao.")
        client.disconnect()
        return

    if is_new_event:
        action_message = {
            "event_id": event_id,
            "zone": zone,
            "decision": decision,
            "actions": actions,
            "tts": "Área monitorada. Verifique a ocorrência." if confirmed else None,
            "physical_actions_integrated": False,
        }
        client.publish(
            "casa/acoes",
            json.dumps(action_message, ensure_ascii=False),
            qos=1,
        )
        logging.info("Evento %s salvo no MySQL: %s", event_id, decision)
    else:
        logging.info("Evento duplicado %s ignorado.", event_id)
    client.ack(message.mid, message.qos)


def main():
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id="seguranca-worker",
        clean_session=False,
    )
    client.manual_ack_set(True)
    client.on_connect = on_connect
    client.on_message = on_message

    while True:
        try:
            client.connect(MQTT_HOST, MQTT_PORT, keepalive=60)
            client.loop_forever()
        except OSError:
            logging.exception("Broker MQTT indisponivel; nova tentativa em 3 segundos.")
            time.sleep(3)


if __name__ == "__main__":
    main()
