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
            return jsonify({"success": True, "message": "로그인 성공", "name": result["name"], "memberNum": result["memberNum"]})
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


# 회원 정보 조회 API
@auth_bp.route("/get_user/<int:member_num>", methods=["GET"])
def get_user(member_num):
    try:
        conn = get_connection()
        cursor = conn.cursor(pymysql.cursors.DictCursor)
        cursor.execute(
            "SELECT name, phone FROM users WHERE memberNum = %s",
            (member_num,)
        )
        result = cursor.fetchone()
        conn.close()
        if result:
            return jsonify({"success": True, "name": result["name"], "phone": result["phone"] or ""})
        return jsonify({"success": False, "message": "사용자 없음"})
    except Exception as e:
        return jsonify({"success": False, "message": f"서버 오류: {e}"})