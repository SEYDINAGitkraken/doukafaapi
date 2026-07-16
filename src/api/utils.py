from flask import request, jsonify, url_for

from src import db
from src.api.errors import bad_request

NOT_IN_DB = "User doesn't in database!"


def get_pagination_params():
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 10, type=int), 100)
    return page, per_page


def paginated_collection(model, endpoint, status=201):
    page, per_page = get_pagination_params()
    data = model.to_collection_dict(model.query, page, per_page, endpoint)
    return jsonify(data), status


def created_response(obj, location_endpoint):
    response = jsonify(obj.to_dict())
    response.status_code = 201
    response.headers['Location'] = url_for(location_endpoint, id=obj.id)
    return response


def get_one(model, id, status=None, message=NOT_IN_DB):
    obj = model.query.get(id)
    if obj is None:
        return bad_request(message)
    if status is None:
        return jsonify(obj.to_dict())
    return jsonify(obj.to_dict()), status


def delete_resource(model, id, not_found_message, success_message, status=None):
    obj = model.query.get(id)
    if obj is None:
        return bad_request(not_found_message)
    db.session.delete(obj)
    db.session.commit()
    body = jsonify({"message": success_message})
    if status is None:
        return body
    return body, status


def create_named_resource(model, location_endpoint):
    data = request.get_json() or {}
    obj = model()
    if 'name' in data and data['name'] != obj.name and \
            model.query.filter_by(name=data['name']).first():
        return bad_request('Please use a different name')
    obj.from_dict(data)
    db.session.add(obj)
    db.session.commit()
    return created_response(obj, location_endpoint)


def update_named_resource(model, id, location_endpoint):
    data = request.get_json() or {}
    obj = model.query.get_or_404(id)
    if 'name' in data and data['name'] == obj.name:
        return bad_request('Please use a different name')
    obj.from_dict(data, True)
    db.session.commit()
    return created_response(obj, location_endpoint)
