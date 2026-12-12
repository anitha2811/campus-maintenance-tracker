import os
from flask import Flask, jsonify, render_template, request
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

ALLOWED_STATUSES = {"open", "in_progress", "resolved"}
MAX_LOCATION_LEN = 100
MAX_DESCRIPTION_LEN = 255


def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "campus_maintenance"),
    )


def validate_non_empty_string(value, max_len, field_name):
    if not isinstance(value, str) or not value.strip():
        return f"'{field_name}' must be a non-empty string."
    if len(value) > max_len:
        return f"'{field_name}' must be at most {max_len} characters."
    return None


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/requests")
def create_request():
    if not request.is_json:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON object."}), 400

    if "location" not in data or "description" not in data:
        return jsonify({"error": "Both 'location' and 'description' are required."}), 400

    loc_err = validate_non_empty_string(data["location"], MAX_LOCATION_LEN, "location")
    if loc_err:
        return jsonify({"error": loc_err}), 400

    desc_err = validate_non_empty_string(data["description"], MAX_DESCRIPTION_LEN, "description")
    if desc_err:
        return jsonify({"error": desc_err}), 400

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            INSERT INTO maintenance_requests (location, description, status)
            VALUES (%s, %s, %s)
            """,
            (data["location"].strip(), data["description"].strip(), "open"),
        )
        conn.commit()
        new_id = cursor.lastrowid

        cursor.execute(
            """
            SELECT request_id, location, description, status
            FROM maintenance_requests
            WHERE request_id = %s
            """,
            (new_id,),
        )
        created = cursor.fetchone()
        return jsonify(created), 201
    except Error as err:
        return jsonify({"error": f"Database error: {err}"}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.get("/requests")
def list_requests():
    status_filter = request.args.get("status")

    if status_filter is not None and status_filter not in ALLOWED_STATUSES:
        return (
            jsonify(
                {
                    "error": "Invalid 'status' filter. Allowed values: open, in_progress, resolved."
                }
            ),
            400,
        )

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        if status_filter is not None:
            cursor.execute(
                """
                SELECT request_id, location, description, status
                FROM maintenance_requests
                WHERE status = %s
                ORDER BY request_id ASC
                """,
                (status_filter,),
            )
        else:
            cursor.execute(
                """
                SELECT request_id, location, description, status
                FROM maintenance_requests
                ORDER BY request_id ASC
                """
            )

        rows = cursor.fetchall()
        return jsonify(rows), 200
    except Error as err:
        return jsonify({"error": f"Database error: {err}"}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()


@app.patch("/requests/<int:request_id>/status")
def update_status(request_id):
    if not request.is_json:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or "status" not in data:
        return jsonify({"error": "'status' field is required."}), 400

    new_status = data["status"]
    if not isinstance(new_status, str) or new_status not in ALLOWED_STATUSES:
        return (
            jsonify(
                {
                    "error": "Invalid 'status'. Allowed values: open, in_progress, resolved."
                }
            ),
            400,
        )

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            """
            UPDATE maintenance_requests
            SET status = %s
            WHERE request_id = %s
            """,
            (new_status, request_id),
        )
        conn.commit()

        if cursor.rowcount == 0:
            return jsonify({"error": f"Request ID {request_id} not found."}), 404

        cursor.execute(
            """
            SELECT request_id, location, description, status
            FROM maintenance_requests
            WHERE request_id = %s
            """,
            (request_id,),
        )
        updated = cursor.fetchone()
        return jsonify(updated), 200
    except Error as err:
        return jsonify({"error": f"Database error: {err}"}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()