ENV_VARS = [
	"MQTT_HOST",
	"MQTT_PORT",
	"MQTT_USER",
	"MQTT_PASS",
	"CALENDAR_IDS"
]

SERVICE_NAME = "calendar-inflow"
SLEEP_TIME = 10
CALENDAR_INTERVAL = 600
EVENT_LOOKAHEAD_DAYS = 7
HEARTBEAT_TOPIC = "heartbeats"
TODAY_TOPIC = "calendar/today"
TODAY_REQUEST_TOPIC = "calendar/today/request"
EVENT_STARTED_TOPIC = "calendar/event/started"
EVENT_ENDED_TOPIC = "calendar/event/ended"
TASK_TOPIC = "tasks"
