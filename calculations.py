def minutes_to_km(minutes, pace):
    return minutes / pace if pace > 0 else 0


def block_km(block_type, value, pace=None):
    """
    Converteer een blok (wu, work, rest, cd) naar km.
    - block_type: "km", "m", "min"
    - value: afstand of tijd
    - pace: minuten per km (voor 'min' type)
    """
    if not value or value == 0:
        return 0

    if block_type == "km":
        return value
    elif block_type == "m":
        return value / 1000
    elif block_type == "min":
        if pace and pace > 0:
            return value / pace  # tijd (min) / pace (min/km) = km
        else:
            return 0
    else:
        return 0


def calculate_day_blocks(row):
    """
    Geeft km per blok terug + totaal.
    row: sqlite3.Row
    """
    wu_pace = row["wu_pace"] or 0
    work_pace = row["work_pace"] or 0
    rest_pace = row["rest_pace"] or 0
    cd_value = row["cd_value"] or 0

    wu_km = block_km(row["wu_type"], row["wu_value"], wu_pace)
    work_km = block_km(row["work_type"], row["work_value"], work_pace)
    rest_km = block_km(row["rest_type"], row["rest_value"], rest_pace)
    cd_km = block_km("km", cd_value)

    total_km = wu_km + row["series_count"] * (work_km + rest_km) + cd_km

    return {
        "wu": wu_km,
        "work": work_km,
        "rest": rest_km,
        "cd": cd_km,
        "total": total_km
    }

def pace_str_to_float(pace_str: str) -> float:
    """
    '4:30' -> 4.5
    """
    try:
        minutes, seconds = pace_str.split(":")
        return int(minutes) + int(seconds) / 60
    except Exception:
        return 0.0


def pace_float_to_str(pace: float) -> str:
    """
    4.5 -> '4:30'
    """
    minutes = int(pace)
    seconds = int(round((pace - minutes) * 60))
    return f"{minutes}:{seconds:02d}"
