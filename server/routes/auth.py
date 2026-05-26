import pymysql.cursors
from flask import Blueprint, request, jsonify
from db.connect import get_connection

auth_bp = Blueprint("auth", __name__)

# 로그인 API
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    try:
        conn = get_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute(
            "SELECT * FROM users WHERE userID = %s AND password = %s",
            (username, password)
        )
        result = cursor.fetchone()
        conn.close()

        if result:
            return jsonify({"success": True, "message": "로그인 성공", "name": result["name"], "userID": result["userID"]})
        else:
            return jsonify({"success": False, "message": "아이디 또는 비밀번호가 틀렸습니다."})

    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})

# 아이디 중복확인 API
@auth_bp.route("/check_id", methods=["POST"])
def check_id():
    data = request.get_json()
    username = data.get("username")

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT userID FROM users WHERE userID = %s",
            (username,)
        )
        result = cursor.fetchone()
        conn.close()

        if result:
            return jsonify({"available": False, "message": "이미 사용중인 아이디입니다."})
        else:
            return jsonify({"available": True, "message": "사용 가능한 아이디입니다."})

    except Exception as e:
        return jsonify({"available": False, "message": f"서버 오류: {e}"})


# 회원가입 API
@auth_bp.route("/signup", methods=["POST"])
def signup():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    name = data.get("name")
    phone = data.get("phone")
    email = data.get("email")
    birth = data.get("birth")

    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (userID, password, name, phone, email, birth) VALUES (%s, %s, %s, %s, %s, %s)",
            (username, password, name, phone, email, birth)
        )
        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "회원가입 성공"})

    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})


# 회원 정보 간단 조회 API (이름 + 전화번호)
@auth_bp.route("/get_user/<string:user_id>", methods=["GET"])
def get_user(user_id):
    try:
        conn = get_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute(
            "SELECT name, phone FROM users WHERE userID = %s",
            (user_id,)
        )
        result = cursor.fetchone()
        conn.close()
        if result:
            return jsonify({"success": True, "name": result["name"], "phone": result["phone"] or ""})
        return jsonify({"success": False, "message": "사용자 없음"})
    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})


# 회원 정보 상세 조회 API
@auth_bp.route("/get_user_detail/<string:user_id>", methods=["GET"])
def get_user_detail(user_id):
    try:
        conn = get_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute(
            "SELECT userID, name, phone, email, birth FROM users WHERE userID = %s",
            (user_id,)
        )
        result = cursor.fetchone()
        conn.close()
        if result:
            return jsonify({
                "success": True,
                "userID":  result["userID"],
                "name":    result["name"] or "",
                "phone":   result["phone"] or "",
                "email":   result["email"] or "",
                "birth":   str(result["birth"]) if result["birth"] else "",
            })
        return jsonify({"success": False, "message": "사용자 없음"})
    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})


# 회원 정보 수정 API
@auth_bp.route("/update_user/<string:user_id>", methods=["PUT"])
def update_user(user_id):
    data     = request.get_json()
    name     = data.get("name", "").strip()
    phone    = data.get("phone", "").strip()
    email    = data.get("email", "").strip()
    birth    = data.get("birth", "").strip()
    new_pw   = data.get("new_password", "").strip()
    cur_pw   = data.get("current_password", "").strip()

    if not name:
        return jsonify({"success": False, "message": "이름을 입력해주세요."})

    try:
        conn   = get_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        if new_pw:
            cursor.execute(
                "SELECT password FROM users WHERE userID = %s", (user_id,)
            )
            row = cursor.fetchone()
            if not row or row["password"] != cur_pw:
                conn.close()
                return jsonify({"success": False, "message": "현재 비밀번호가 틀렸습니다."})
            cursor.execute(
                "UPDATE users SET name=%s, phone=%s, email=%s, birth=%s, password=%s WHERE userID=%s",
                (name, phone, email, birth or None, new_pw, user_id)
            )
        else:
            cursor.execute(
                "UPDATE users SET name=%s, phone=%s, email=%s, birth=%s WHERE userID=%s",
                (name, phone, email, birth or None, user_id)
            )

        conn.commit()
        conn.close()
        return jsonify({"success": True, "name": name})
    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})


# 회원 탈퇴 API
@auth_bp.route("/delete_user/<string:user_id>", methods=["DELETE"])
def delete_user(user_id):
    data   = request.get_json(silent=True) or {}
    cur_pw = data.get("current_password", "").strip()

    try:
        conn   = get_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        # 비밀번호 확인
        cursor.execute("SELECT password FROM users WHERE userID = %s", (user_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return jsonify({"success": False, "message": "사용자 없음"})
        if row["password"] != cur_pw:
            conn.close()
            return jsonify({"success": False, "message": "비밀번호가 틀렸습니다."})

        # 연관 데이터 삭제: medi_records → medi_settings → medi_inform → users
        cursor.execute(
            """DELETE r FROM medi_records r
               JOIN medi_settings s ON r.setting_id = s.setting_id
               JOIN medi_inform   m ON s.medi_id    = m.medi_id
               WHERE m.userID = %s""",
            (user_id,)
        )
        cursor.execute(
            """DELETE s FROM medi_settings s
               JOIN medi_inform m ON s.medi_id = m.medi_id
               WHERE m.userID = %s""",
            (user_id,)
        )
        cursor.execute("DELETE FROM medi_inform WHERE userID = %s", (user_id,))
        cursor.execute("DELETE FROM users WHERE userID = %s", (user_id,))

        conn.commit()
        conn.close()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})