from datetime import timedelta

DOMAIN = "daikin_one_local"
DEFAULT_PORT = 80
UPDATE_INTERVAL = timedelta(seconds=60)
CONF_HOST = "host"
CONF_PORT = "port"

EQUIPMENT_STATES = {
    1: "Cooling",
    2: "Overcooling for dehumidification",
    3: "Heating",
    4: "Fan",
    5: "Idle",
    6: "Waiting to Cool",
    7: "Waiting to Heat",
    8: "Auxiliary Heat",
}
