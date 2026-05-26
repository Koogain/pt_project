import pymysql.cursors
import calendar as pycalendar
from flask import Blueprint, request, jsonify
from db.connect import get_connection
from datetime import datetime, date, timedelta

records_bp = Blueprint("records", __name__)

DAY_NAMES = ["월", "화", "수", "목", "금", "토", "일"]


def _sec_to_hhmm(td):
    total = int(td.total_seconds())
    return f"{total // 3600:02d}:{(total % 3600) // 60:02d}"


@records_bp.route("/record_taken", methods=["POST"])
def record_taken():
    """복용 완료 기록 (setting_id 기준)"""
    data       = request.get_json()
    setting_id = data.get("setting_id")

    if not setting_id:
        return jsonify({"success": False, "message": "setting_id 누락"})

    try:
        conn   = get_connection()
        cursor = conn.cursor()
        now    = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        today  = date.today().strftime("%Y-%m-%d")

        # 오늘 날짜에 이미 기록이 있으면 UPDATE, 없으면 INSERT
        cursor.execute(
            "SELECT record_id FROM medi_records WHERE setting_id=%s AND DATE(taken_time)=%s",
            (setting_id, today)
        )
        row = cursor.fetchone()

        if row:
            cursor.execute(
                "UPDATE medi_records SET taken_time=%s, status=1 WHERE record_id=%s",
                (now, row[0])
            )
        else:
            cursor.execute(
                "INSERT INTO medi_records (setting_id, taken_time, status) VALUES (%s, %s, 1)",
                (setting_id, now)
            )

        conn.commit()
        conn.close()
        return jsonify({"success": True})

    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})


@records_bp.route("/get_today_schedule/<string:user_id>", methods=["GET"])
def get_today_schedule(user_id):
    """오늘 복용 일정 + 복용 여부"""
    today       = date.today()
    day_of_week = today.weekday()   # 0=월 ~ 6=일
    today_str   = today.strftime("%Y-%m-%d")

    try:
        conn   = get_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 오늘 요일에 설정된 알람 목록
        cursor.execute(
            """SELECT s.setting_id, s.alarm_time, m.medi_id, m.medi_name, m.photo_path
               FROM medi_settings s
               JOIN medi_inform m ON s.medi_id = m.medi_id
               WHERE m.userID = %s AND s.day_of_week = %s AND s.alarm_enabled = 1
               ORDER BY s.alarm_time""",
            (user_id, day_of_week)
        )
        alarms = cursor.fetchall()

        result = []
        for alarm in alarms:
            alarm_str = _sec_to_hhmm(alarm["alarm_time"])

            # 오늘 기록 확인
            cursor.execute(
                "SELECT record_id, taken_time, status FROM medi_records "
                "WHERE setting_id=%s AND DATE(taken_time)=%s",
                (alarm["setting_id"], today_str)
            )
            rec = cursor.fetchone()

            result.append({
                "setting_id":  alarm["setting_id"],
                "medi_id":     alarm["medi_id"],
                "medi_name":   alarm["medi_name"],
                "photo_path":  alarm["photo_path"],
                "alarm_time":  alarm_str,
                "taken_time":  str(rec["taken_time"]) if rec and rec["taken_time"] else None,
                "status":      rec["status"] if rec else None,  # None=미기록, 1=복용
            })

        conn.close()
        return jsonify({"success": True, "schedule": result})

    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})


@records_bp.route("/get_records_by_date/<string:user_id>/<string:target_date>", methods=["GET"])
def get_records_by_date(user_id, target_date):
    """특정 날짜의 복용 기록 조회 (target_date: YYYY-MM-DD)"""
    try:
        dt          = datetime.strptime(target_date, "%Y-%m-%d")
        day_of_week = dt.weekday()

        conn   = get_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 해당 날짜 요일에 설정된 알람 전체
        cursor.execute(
            """SELECT s.setting_id, s.alarm_time, m.medi_id, m.medi_name, m.photo_path
               FROM medi_settings s
               JOIN medi_inform m ON s.medi_id = m.medi_id
               WHERE m.userID = %s AND s.day_of_week = %s AND s.alarm_enabled = 1
               ORDER BY s.alarm_time""",
            (user_id, day_of_week)
        )
        alarms = cursor.fetchall()

        result = []
        for alarm in alarms:
            cursor.execute(
                "SELECT record_id, taken_time, status FROM medi_records "
                "WHERE setting_id=%s AND DATE(taken_time)=%s",
                (alarm["setting_id"], target_date)
            )
            rec = cursor.fetchone()

            result.append({
                "setting_id": alarm["setting_id"],
                "medi_id":    alarm["medi_id"],
                "medi_name":  alarm["medi_name"],
                "photo_path": alarm["photo_path"],
                "alarm_time": _sec_to_hhmm(alarm["alarm_time"]),
                "taken_time": str(rec["taken_time"]) if rec and rec["taken_time"] else None,
                "status":     rec["status"] if rec else None,
            })

        conn.close()
        return jsonify({"success": True, "records": result})

    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})


@records_bp.route("/get_monthly_stats/<string:user_id>/<string:year_month>", methods=["GET"])
def get_monthly_stats(user_id, year_month):
    """월별 날짜별 복용률 (year_month: YYYY-MM)
    - 각 날짜의 총 알람 수 vs 실제 복용 수를 반환
    """
    try:
        conn   = get_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 해당 월의 복용 기록 (taken_time 기준)
        cursor.execute(
            """SELECT DATE(r.taken_time) AS day, COUNT(*) AS taken
               FROM medi_records r
               JOIN medi_settings s ON r.setting_id = s.setting_id
               JOIN medi_inform   m ON s.medi_id    = m.medi_id
               WHERE m.userID = %s
                 AND DATE_FORMAT(r.taken_time, '%%Y-%%m') = %s
                 AND r.status = 1
               GROUP BY DATE(r.taken_time)
               ORDER BY day""",
            (user_id, year_month)
        )
        taken_rows = cursor.fetchall()

        # 날짜별 총 알람 수는 요일 기반으로 계산
        import calendar
        year, month = map(int, year_month.split("-"))
        _, days_in_month = calendar.monthrange(year, month)

        # 요일별 알람 개수 미리 계산
        cursor.execute(
            """SELECT s.day_of_week, COUNT(*) AS cnt
               FROM medi_settings s
               JOIN medi_inform m ON s.medi_id = m.medi_id
               WHERE m.userID = %s AND s.alarm_enabled = 1
               GROUP BY s.day_of_week""",
            (user_id,)
        )
        dow_counts = {row["day_of_week"]: row["cnt"] for row in cursor.fetchall()}

        conn.close()

        taken_map = {str(row["day"]): row["taken"] for row in taken_rows}

        stats = {}
        for d in range(1, days_in_month + 1):
            day_dt  = date(year, month, d)
            day_str = day_dt.strftime("%Y-%m-%d")
            dow     = day_dt.weekday()
            total   = dow_counts.get(dow, 0)
            taken   = taken_map.get(day_str, 0)
            if total > 0:
                stats[day_str] = {
                    "total": total,
                    "taken": taken,
                    "rate":  round(taken / total * 100),
                }

        return jsonify({"success": True, "stats": stats})

    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})


def _count_scheduled(dow_counts, start_d, end_d):
    """start_d ~ end_d (포함) 범위의 총 알람 수"""
    total = 0
    d = start_d
    while d <= end_d:
        total += dow_counts.get(d.weekday(), 0)
        d += timedelta(days=1)
    return total


@records_bp.route("/get_graph_stats/<string:user_id>", methods=["GET"])
def get_graph_stats(user_id):
    """그래프 화면용 통계
    - monthly: 최근 6개월 복약률
    - weekly:  이번 달 주차별 복약률
    - per_medi: 약별 복약률 (이번 달)
    """
    try:
        today = date.today()
        conn   = get_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 전체 요일별 알람 개수
        cursor.execute(
            """SELECT s.day_of_week, COUNT(*) AS cnt
               FROM medi_settings s
               JOIN medi_inform m ON s.medi_id = m.medi_id
               WHERE m.userID = %s AND s.alarm_enabled = 1
               GROUP BY s.day_of_week""",
            (user_id,)
        )
        dow_counts = {row["day_of_week"]: row["cnt"] for row in cursor.fetchall()}

        def taken_count(start_d, end_d, medi_id=None):
            sql = """SELECT COUNT(*) AS cnt FROM medi_records r
                     JOIN medi_settings s ON r.setting_id = s.setting_id
                     JOIN medi_inform   m ON s.medi_id    = m.medi_id
                     WHERE m.userID = %s AND r.status = 1
                       AND DATE(r.taken_time) BETWEEN %s AND %s"""
            params = [user_id, start_d, end_d]
            if medi_id is not None:
                sql += " AND m.medi_id = %s"
                params.append(medi_id)
            cursor.execute(sql, tuple(params))
            return cursor.fetchone()["cnt"]

        # ── 월별 (최근 6개월) ─────────────────────────
        monthly = []
        y, m = today.year, today.month
        months_seq = []
        for i in range(5, -1, -1):
            mm = m - i
            yy = y
            while mm < 1:
                mm += 12
                yy -= 1
            months_seq.append((yy, mm))

        for yy, mm in months_seq:
            _, days_in_m = pycalendar.monthrange(yy, mm)
            start_d = date(yy, mm, 1)
            end_d   = date(yy, mm, days_in_m)
            if end_d > today:
                end_d = today
            total = _count_scheduled(dow_counts, start_d, end_d)
            taken = taken_count(start_d, end_d)
            rate  = round(taken / total * 100) if total > 0 else 0
            is_this = (yy == today.year and mm == today.month)
            monthly.append({
                "label": "이번달" if is_this else f"{mm}월",
                "rate":  rate,
            })

        # ── 주차별 (이번 달) ─────────────────────────
        weekly = []
        _, days_this = pycalendar.monthrange(today.year, today.month)
        week_ranges = [(1, 7), (8, 14), (15, 21), (22, days_this)]
        for idx, (s, e) in enumerate(week_ranges, start=1):
            start_d = date(today.year, today.month, s)
            end_d   = date(today.year, today.month, min(e, days_this))
            if start_d > today:
                weekly.append({"label": f"{idx}주", "rate": 0})
                continue
            if end_d > today:
                end_d = today
            total = _count_scheduled(dow_counts, start_d, end_d)
            taken = taken_count(start_d, end_d)
            rate  = round(taken / total * 100) if total > 0 else 0
            weekly.append({"label": f"{idx}주", "rate": rate})

        # ── 약별 복약률 (이번 달) ─────────────────────────
        cursor.execute(
            "SELECT medi_id, medi_name FROM medi_inform WHERE userID = %s ORDER BY medi_id",
            (user_id,)
        )
        medis = cursor.fetchall()

        # 약별 요일 알람 개수
        cursor.execute(
            """SELECT s.medi_id, s.day_of_week, COUNT(*) AS cnt
               FROM medi_settings s
               JOIN medi_inform m ON s.medi_id = m.medi_id
               WHERE m.userID = %s AND s.alarm_enabled = 1
               GROUP BY s.medi_id, s.day_of_week""",
            (user_id,)
        )
        medi_dow = {}
        for row in cursor.fetchall():
            medi_dow.setdefault(row["medi_id"], {})[row["day_of_week"]] = row["cnt"]

        m_start = date(today.year, today.month, 1)
        per_medi = []
        for medi in medis:
            mdc   = medi_dow.get(medi["medi_id"], {})
            total = _count_scheduled(mdc, m_start, today)
            taken = taken_count(m_start, today, medi_id=medi["medi_id"])
            rate  = round(taken / total * 100) if total > 0 else 0
            per_medi.append({"name": medi["medi_name"], "rate": rate})

        conn.close()
        return jsonify({
            "success":  True,
            "monthly":  monthly,
            "weekly":   weekly,
            "per_medi": per_medi,
        })

    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})
