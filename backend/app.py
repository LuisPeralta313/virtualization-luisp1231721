import os
from datetime import datetime, timezone
from flask import Flask, jsonify, request
from flask_cors import CORS
from pymongo import MongoClient, ReturnDocument
from pymongo.errors import PyMongoError
from bson import ObjectId
from bson.errors import InvalidId
from dotenv import load_dotenv

load_dotenv()

MONGO_HOST    = os.environ.get("MONGO_HOST", "mongo_db")
MONGO_PORT    = int(os.environ.get("MONGO_PORT", "27017"))
MONGO_USER    = os.environ["MONGO_ROOT_USER"]
MONGO_PASS    = os.environ["MONGO_ROOT_PASSWORD"]
MONGO_DB      = os.environ["MONGO_DB_NAME"]
CORS_ORIGINS  = os.environ.get("CORS_ORIGINS", "http://localhost:3000")

app = Flask(__name__)
CORS(app, origins=CORS_ORIGINS)

_client = MongoClient(
    host=MONGO_HOST,
    port=MONGO_PORT,
    username=MONGO_USER,
    password=MONGO_PASS,
    authSource="admin",
)
_db     = _client[MONGO_DB]
matches = _db["matches"]

VALID_MAPS    = {"dust2", "mirage", "inferno", "nuke", "ancient", "anubis", "train"}
VALID_TEAMS   = {"CT", "T"}
VALID_RESULTS = {"W", "L"}


def _serialize(doc):
    doc["_id"] = str(doc["_id"])
    return doc


def _now():
    return datetime.now(timezone.utc).isoformat()


def _is_non_negative_number(val):
    return not isinstance(val, bool) and isinstance(val, (int, float)) and val >= 0


def _validate(data, require_all):
    errors = []

    if require_all or "date" in data:
        date = data.get("date")
        if not date or not isinstance(date, str):
            errors.append("date: requerido, formato YYYY-MM-DD")
        else:
            try:
                datetime.strptime(date, "%Y-%m-%d")
            except ValueError:
                errors.append("date: debe ser YYYY-MM-DD")

    if require_all or "map" in data:
        if data.get("map") not in VALID_MAPS:
            errors.append(f"map: debe ser uno de {sorted(VALID_MAPS)}")

    if require_all or "team" in data:
        if data.get("team") not in VALID_TEAMS:
            errors.append("team: debe ser 'CT' o 'T'")

    if require_all or "result" in data:
        if data.get("result") not in VALID_RESULTS:
            errors.append("result: debe ser 'W' o 'L'")

    for field in ("kills", "deaths", "assists"):
        if require_all or field in data:
            val = data.get(field)
            if val is None or isinstance(val, bool) or not isinstance(val, int) or val < 0:
                errors.append(f"{field}: entero >= 0 requerido")

    if require_all or "rating" in data:
        val = data.get("rating")
        if not _is_non_negative_number(val):
            errors.append("rating: número >= 0 requerido")

    return errors


@app.route("/api/health")
def health():
    try:
        _client.admin.command("ping")
        return jsonify({"status": "ok", "mongo": "connected"})
    except PyMongoError:
        return jsonify({"status": "error", "mongo": "disconnected"}), 500


@app.route("/api/matches", methods=["GET"])
def list_matches():
    try:
        return jsonify([_serialize(d) for d in matches.find().sort("date", -1)])
    except PyMongoError:
        return jsonify({"error": "database error"}), 500


@app.route("/api/matches/<match_id>", methods=["GET"])
def get_match(match_id):
    try:
        oid = ObjectId(match_id)
    except InvalidId:
        return jsonify({"error": "id inválido"}), 400
    try:
        doc = matches.find_one({"_id": oid})
    except PyMongoError:
        return jsonify({"error": "database error"}), 500
    if doc is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(_serialize(doc))


@app.route("/api/matches", methods=["POST"])
def create_match():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "JSON body inválido o ausente"}), 400
    errors = _validate(data, require_all=True)
    if errors:
        return jsonify({"error": "; ".join(errors)}), 400
    doc = {
        "date":      data["date"],
        "map":       data["map"],
        "team":      data["team"],
        "kills":     int(data["kills"]),
        "deaths":    int(data["deaths"]),
        "assists":   int(data["assists"]),
        "rating":    float(data["rating"]),
        "result":    data["result"],
        "notes":     data.get("notes", ""),
        "createdAt": _now(),
        "updatedAt": _now(),
    }
    try:
        result = matches.insert_one(doc)
        doc["_id"] = str(result.inserted_id)
        return jsonify(doc), 201
    except PyMongoError:
        return jsonify({"error": "database error"}), 500


@app.route("/api/matches/<match_id>", methods=["PUT"])
def update_match(match_id):
    try:
        oid = ObjectId(match_id)
    except InvalidId:
        return jsonify({"error": "id inválido"}), 400
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "JSON body inválido o ausente"}), 400
    errors = _validate(data, require_all=False)
    if errors:
        return jsonify({"error": "; ".join(errors)}), 400
    fields = {}
    for key in ("date", "map", "team", "result", "notes"):
        if key in data:
            fields[key] = data[key]
    for key in ("kills", "deaths", "assists"):
        if key in data:
            fields[key] = int(data[key])
    if "rating" in data:
        fields["rating"] = float(data["rating"])
    fields["updatedAt"] = _now()
    try:
        doc = matches.find_one_and_update(
            {"_id": oid},
            {"$set": fields},
            return_document=ReturnDocument.AFTER,
        )
    except PyMongoError:
        return jsonify({"error": "database error"}), 500
    if doc is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(_serialize(doc))


@app.route("/api/matches/<match_id>", methods=["DELETE"])
def delete_match(match_id):
    try:
        oid = ObjectId(match_id)
    except InvalidId:
        return jsonify({"error": "id inválido"}), 400
    try:
        result = matches.delete_one({"_id": oid})
    except PyMongoError:
        return jsonify({"error": "database error"}), 500
    if result.deleted_count == 0:
        return jsonify({"error": "not found"}), 404
    return "", 204


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
