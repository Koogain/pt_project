import pymysql.cursors
from flask import Blueprint, request, jsonify
from db.connect import get_connection
from collections import defaultdict

medi_bp = Blueprint("medi", __name__)

DAY_NAMES = ["월", "화", "수", "목", "금", "토", "일"]


@medi_bp.route("/register_medi", methods=["POST"])
def register_medi():
    data = request.get_json()
    member_num  = data.get("memberNum")
    medi_name   = data.get("medi_name", "").strip()
    medi_type   = data.get("medi_type")
    purpose     = data.get("purpose", "").strip()
    photo_path  = data.get("photo_path")
    schedule    = data.get("schedule", {})   # {"월": ["08:00", "13:00"], ...}

    if not medi_name:
        return jsonify({"success": False, "message": "약 이름이 없습니다."})

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT COALESCE(MAX(slot_num), 0) + 1 FROM medi_inform WHERE memberNum = %s",
            (member_num,)
        )
        slot_num = cursor.fetchone()[0]

        cursor.execute(
            """INSERT INTO medi_inform (memberNum, slot_num, medi_name, photo_path, purpose, medi_type)
               VALUES (%s, %s, %s, %s, %s, %s)""",
            (member_num, slot_num, medi_name, photo_path, purpose, medi_type)
        )
        medi_id = cursor.lastrowid

        for day_name, times in schedule.items():
            if day_name in DAY_NAMES:
                day_of_week = DAY_NAMES.index(day_name)
                for t in times:
                    cursor.execute(
                        """INSERT INTO medi_settings (medi_id, day_of_week, alarm_time, alarm_enabled)
                           VALUES (%s, %s, %s, 1)""",
                        (medi_id, day_of_week, t)
                    )

        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "등록 완료"})

    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})


@medi_bp.route("/get_medi/<int:member_num>", methods=["GET"])
def get_medi(member_num):
    try:
        conn = get_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        cursor.execute(
            "SELECT * FROM medi_inform WHERE memberNum = %s ORDER BY slot_num",
            (member_num,)
        )
        meds = cursor.fetchall()

        result = []
        for med in meds:
            cursor.execute(
                "SELECT day_of_week, alarm_time FROM medi_settings WHERE medi_id = %s AND alarm_enabled = 1 ORDER BY day_of_week, alarm_time",
                (med["medi_id"],)
            )
            settings = cursor.fetchall()

            schedule = defaultdict(list)
            for s in settings:
                day_name = DAY_NAMES[s["day_of_week"]]
                total_sec = int(s["alarm_time"].total_seconds())
                t = f"{total_sec // 3600:02d}:{(total_sec % 3600) // 60:02d}"
                schedule[day_name].append(t)

            result.append({
                "medi_id":    med["medi_id"],
                "medi_name":  med["medi_name"],
                "medi_type":  med["medi_type"],
                "purpose":    med["purpose"],
                "photo_path": med["photo_path"],
                "schedule":   dict(schedule),
            })

        conn.close()
        return jsonify({"success": True, "meds": result})

    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})


@medi_bp.route("/update_medi/<int:medi_id>", methods=["PUT"])
def update_medi(medi_id):
    data = request.get_json()
    medi_name  = data.get("medi_name", "").strip()
    medi_type  = data.get("medi_type")
    purpose    = data.get("purpose", "").strip()
    photo_path = data.get("photo_path")
    schedule   = data.get("schedule", {})

    if not medi_name:
        return jsonify({"success": False, "message": "약 이름이 없습니다."})

    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """UPDATE medi_inform
               SET medi_name=%s, medi_type=%s, purpose=%s, photo_path=%s
               WHERE medi_id=%s""",
            (medi_name, medi_type, purpose, photo_path, medi_id)
        )

        # 기존 일정 삭제 후 새 일정 삽입
        cursor.execute("DELETE FROM medi_settings WHERE medi_id=%s", (medi_id,))
        for day_name, times in schedule.items():
            if day_name in DAY_NAMES:
                day_of_week = DAY_NAMES.index(day_name)
                for t in times:
                    cursor.execute(
                        """INSERT INTO medi_settings (medi_id, day_of_week, alarm_time, alarm_enabled)
                           VALUES (%s, %s, %s, 1)""",
                        (medi_id, day_of_week, t)
                    )

        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "수정 완료"})

    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})


@medi_bp.route("/delete_medi/<int:medi_id>", methods=["DELETE"])
def delete_medi(medi_id):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM medi_settings WHERE medi_id = %s", (medi_id,))
        cursor.execute("DELETE FROM medi_inform WHERE medi_id = %s", (medi_id,))
        conn.commit()
        conn.close()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})
