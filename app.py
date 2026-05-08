from flask import Flask, request, jsonify,render_template
from flask_cors import CORS
from models import db, Profile
import requests
from dotenv import load_dotenv
import os
from datetime import datetime

load_dotenv()

app = Flask(__name__)

database_url = os.getenv("DATABASE_URL") or os.getenv("SQLALCHEMY_DATABASE_URI")
if database_url and database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = database_url or "sqlite:///names.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = os.getenv("SQLALCHEMY_TRACK_MODIFICATIONS", "False").lower() in ("true", "1", "yes")

db.init_app(app)
CORS(app)

@app.route('/')
def index():
    return render_template('index.html')

def external_api_error(external_api):
    return jsonify({
        'status': 'error',
        'message': f'{external_api} returned an invalid response'
    }), 502

def error_response(message, status_code):
    return jsonify({
        'status': 'error',
        'message': message
    }), status_code

@app.route('/api/profile')
def get_profile():
    name = request.args.get('name')
    if not name:
        return error_response('Missing or empty name', 400)
    
    existing_profile = Profile.query.filter_by(name=name).first()
    if existing_profile:
        top_country = None
        if existing_profile.country_id is not None or existing_profile.country_probability is not None:
            top_country = {
                'country_id': existing_profile.country_id,
                'probability': existing_profile.country_probability
            }

        return jsonify({
            'status': 'success',
            'message': 'Profile already exists',
            'data': {
                'requested_name': existing_profile.name,
                'timestamp': existing_profile.created_at.isoformat(),
                'gender_prediction': {
                    'gender': existing_profile.gender,
                    'gender_probability': existing_profile.gender_probability,
                    'sample_size': existing_profile.sample_size
                },
                'age_prediction': {
                    'age': existing_profile.age,
                    'age_group': existing_profile.age_group,
                    'sample_size': existing_profile.sample_size
                },
                'nationality_prediction': {
                    'top_country': top_country,
                    'countries': []
                }
            }
        })
    try:
        gender_response = requests.get(f'https://api.genderize.io?name={name}').json()
        
        age_response = requests.get(f'https://api.agify.io?name={name}').json()
        
        nationality_response = requests.get(f'https://api.nationalize.io?name={name}').json()
        
        if (
            gender_response.get("gender") is None
            or gender_response.get("count", 0) == 0
        ):

           return jsonify({external_api_error("Genderize")})

        # Agify validation
        if age_response.get("age") is None:

           return jsonify({external_api_error("Agify")})

        # Nationalize validation
        countries = nationality_response.get("country", [])

        if not countries:

            return jsonify({external_api_error("Nationalize")})
        
        age = age_response.get('age')
        if age is None:
            age_group = 'Unknown'
        elif 0 <= age <= 12:
            age_group = 'Child'
        elif 13 <= age <= 19:
            age_group = 'Teenager'
        elif 20 <= age <= 59:
            age_group = 'Adult'
        else:
            age_group = 'Senior'
            
        countries = nationality_response.get('country', [])
        
        top_country = None
        
        if countries:
            top_country = max(
                countries,
                key=lambda country: country['probability']
            )
        
        formatted_response = {
            'status': 'success',
            'message': 'Profile created successfully',
            'data': {
                'requested_name': name,
                'timestamp': datetime.utcnow().isoformat(),
                
                'gender_prediction': {
                    'gender': gender_response.get('gender'),
                    'gender_probability': gender_response.get('probability'),
                    'sample_size': gender_response.get('count')
                },
                
                'age_prediction': {
                    'age': age,
                    'age_group': age_group,
                    'sample_size': age_response.get('count')
                },
                
                'nationality_prediction': {
                    'countries': countries,
                    'top_country': top_country
                }
            }
        }
        new_profile = Profile(
            name=name,
            gender=gender_response.get('gender'),
            gender_probability=gender_response.get('probability'),
            sample_size=gender_response.get('count'),
            age=age,
            age_group=age_group,
            country_id=top_country['country_id'] if top_country else None,
            country_probability=top_country['probability'] if top_country else None
        )
        db.session.add(new_profile)
        db.session.commit()
        return jsonify(formatted_response)
    except Exception as e:
        return error_response('Upstream or Server failure: ' + str(e), 500)

@app.route('/api/profiles/<int:profile_id>')
def get_profile_by_id(profile_id):
    profile = Profile.query.get(profile_id)
    if not profile:
        return error_response('Profile not found', 404)
    return jsonify({
        'id': profile.id,
        'name': profile.name,
        'gender': profile.gender,
        'gender_probability': profile.gender_probability,
        'sample_size': profile.sample_size,
        'age': profile.age,
        'age_group': profile.age_group,
        'country_id': profile.country_id,
        'country_probability': profile.country_probability,
        'created_at': profile.created_at.isoformat()
    })
    
@app.route('/api/profiles')
def get_all_profiles():
    profiles = Profile.query.order_by(Profile.created_at.desc()).all()
    return jsonify([{
        'id': profile.id,
        'name': profile.name,
        'gender': profile.gender,
        'gender_probability': profile.gender_probability,
        'sample_size': profile.sample_size,
        'age': profile.age,
        'age_group': profile.age_group,
        'country_id': profile.country_id,
        'country_probability': profile.country_probability,
        'created_at': profile.created_at.isoformat()
    } for profile in profiles])
    
@app.route('/api/profiles/<int:profile_id>', methods=['DELETE'])
def delete_profile(profile_id):
    profile = Profile.query.get(profile_id)
    if not profile:
        return error_response('Profile not found', 404)
    db.session.delete(profile)
    db.session.commit()
    return jsonify({'status': 'success', 'message': 'Profile deleted successfully'})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()

    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)