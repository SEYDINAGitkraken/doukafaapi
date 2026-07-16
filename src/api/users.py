from flask import request, jsonify, abort
from src import db
from src.api import bp
from src.api.errors import bad_request
from src.api.auth import token_auth, basic_auth
from src.api.utils import (
    created_response,
    delete_resource,
    get_one,
    paginated_collection,
)

from src.models import User, UserRoles

# registed user
@bp.route('/users', methods=['POST'])
def create_user():
    data = request.get_json() or {}
    if 'username' not in data or 'email' not in data or 'password' not in data:
        return bad_request('must include username, email and password fields')
    if User.query.filter_by(username=data['username']).first():
        return bad_request('please use a different username')
    if User.query.filter_by(email=data['email']).first():
        return bad_request('please use a different email address')

    user = User()
    user.from_dict(data, new_user=True)
    db.session.add(user)
    db.session.commit()
    return created_response(user, 'api.get_user')

@bp.route('/users/<int:id>', methods = ['PUT'])
# @token_auth.login_required
def update_user(id):
    if token_auth.current_user().id != id:
        abort(403)
    user = User.query.get_or_404(id)
    data = request.get_json() or {} 
    if 'username' in data and data['username']!=user.username and User.query.filter_by(username=data['username']).first():
        return bad_request('Please use a different username')
    if 'email' in data and data['email']!=user.email and  User.query.filter_by(email=data['email']).first():
        return bad_request('Please use a different email address')
    user.from_dict(data, new_user=False)
    db.session.commit()
    return jsonify(user.to_dict())

# get one user
@bp.route('/users/<int:id>', methods = ['GET'])
# @token_auth.login_required
def get_user(id):
    return get_one(User, id)

# deleted user
@bp.route('/users/<int:id>', methods = ['DELETE'])
def delete_user(id):
    return delete_resource(
        User, id,
        "User doesn't in database!",
        "The user is deleting with successfull",
    )

# get all users
@bp.route('/users', methods=['GET'])
def get_users():
    return paginated_collection(User, 'api.get_users', status=200)


@bp.route('/users/profile', methods = ['POST', 'GET'])
@token_auth.login_required
def profile():
    user_token = basic_auth.current_user()    
    user = User.query.get_or_404(user_token.id)
    if request.method == 'GET':
        return jsonify(user.to_dict())
    if request.method == 'POST':
        # print(request.get_json())
        data = request.get_json() or {}
        if 'image' in data:
            user.upload(data['image'])
        user.from_dict(data, new_user=False)
        # db.session.commit()
        # user_up = user.to_dict()
        # user_up['message'] = "User is updated with successfull"
        return jsonify({'user_up':''})
