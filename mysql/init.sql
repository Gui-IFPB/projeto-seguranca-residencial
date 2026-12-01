USE seguranca;

CREATE TABLE IF NOT EXISTS events (
    event_id CHAR(36) NOT NULL PRIMARY KEY,
    occurred_at DATETIME(6) NOT NULL,
    device_id VARCHAR(64) NOT NULL,
    zone VARCHAR(64) NOT NULL,
    classification VARCHAR(64) NOT NULL,
    signals JSON NOT NULL,
    decision VARCHAR(64) NOT NULL,
    actions JSON NOT NULL,
    media_ref VARCHAR(255) NULL,
    notification_status VARCHAR(32) NOT NULL,
    created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    INDEX idx_events_time (occurred_at),
    INDEX idx_events_zone (zone)
);
