import datetime

def is_class_time():
    now = datetime.datetime.now().strftime("%H:%M")

    slots = [
        ("10:00","10:10"),
        ("11:00","11:10"),
        ("12:00","12:10"),
        ("02:00","02:10"),
        ("03:00","03:50")
    ]

    for start,end in slots:
        if start <= now <= end:
            return True

    return False
