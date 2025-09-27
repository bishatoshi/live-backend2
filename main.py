from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)  # تفعيل CORS للتواصل مع Frontend

# مفتاح API - استبدله بمفتاحك الفعلي من football-data.org أو أي خدمة أخرى
API_KEY = "e2bc2c5c077cb4ca066a6bf1d278c68f"
BASE_URL = "https://api.football-data.org/v4"

# بيانات الدوريات (رموز الدوريات من football-data.org)
LEAGUES = {
    "الدوري السعودي": "SA",  # رمز افتراضي - قد يحتاج تعديل
    "الدوري الإنجليزي": "PL",
    "الدوري الإسباني": "PD",
    "الدوري الإيطالي": "SA",
    "الدوري الألماني": "BL1",
    "الدوري الفرنسي": "FL1",
    "دوري أبطال أوروبا": "CL",
    "الدوري الأوروبي": "EL",
    "تصفيات كأس العالم": "WC"  # رمز افتراضي
}

@app.route('/api/matches', methods=['GET'])
def get_matches():
    """جلب المباريات الحية والقادمة"""
    try:
        # تحديد نوع البطولات المطلوبة
        league_type = request.args.get('league', 'all')
        
        headers = {
            'X-Auth-Token': API_KEY
        }
        
        matches_data = []
        
        # إذا طلب جميع البطولات أو بطولات محددة
        if league_type == 'all' or league_type in LEAGUES:
            # تاريخ اليوم والغد للبحث عن المباريات
            date_from = datetime.now().strftime('%Y-%m-%d')
            date_to = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')
            
            # جلب المباريات من football-data.org
            if league_type == 'all':
                for league_name, league_code in LEAGUES.items():
                    url = f"{BASE_URL}/competitions/{league_code}/matches"
                    params = {
                        'dateFrom': date_from,
                        'dateTo': date_to,
                        'status': 'SCHEDULED,LIVE'
                    }
                    
                    response = requests.get(url, headers=headers, params=params)
                    if response.status_code == 200:
                        data = response.json()
                        for match in data.get('matches', []):
                            match_data = {
                                'id': match['id'],
                                'league': league_name,
                                'homeTeam': match['homeTeam']['name'],
                                'awayTeam': match['awayTeam']['name'],
                                'date': match['utcDate'],
                                'status': match['status'],
                                'score': match.get('score', {})
                            }
                            matches_data.append(match_data)
            else:
                # جلب مباريات دوري محدد
                league_code = LEAGUES[league_type]
                url = f"{BASE_URL}/competitions/{league_code}/matches"
                params = {
                    'dateFrom': date_from,
                    'dateTo': date_to,
                    'status': 'SCHEDULED,LIVE'
                }
                
                response = requests.get(url, headers=headers, params=params)
                if response.status_code == 200:
                    data = response.json()
                    for match in data.get('matches', []):
                        match_data = {
                            'id': match['id'],
                            'league': league_type,
                            'homeTeam': match['homeTeam']['name'],
                            'awayTeam': match['awayTeam']['name'],
                            'date': match['utcDate'],
                            'status': match['status'],
                            'score': match.get('score', {})
                        }
                        matches_data.append(match_data)
        
        return jsonify({
            'success': True,
            'matches': matches_data,
            'count': len(matches_data)
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/leagues', methods=['GET'])
def get_leagues():
    """جلب قائمة البطولات المتاحة"""
    return jsonify({
        'success': True,
        'leagues': list(LEAGUES.keys())
    })

@app.route('/api/live', methods=['GET'])
def get_live_matches():
    """جلب المباريات الحية فقط"""
    try:
        headers = {'X-Auth-Token': API_KEY}
        matches_data = []
        
        for league_name, league_code in LEAGUES.items():
            url = f"{BASE_URL}/competitions/{league_code}/matches"
            params = {'status': 'LIVE'}
            
            response = requests.get(url, headers=headers, params=params)
            if response.status_code == 200:
                data = response.json()
                for match in data.get('matches', []):
                    match_data = {
                        'id': match['id'],
                        'league': league_name,
                        'homeTeam': match['homeTeam']['name'],
                        'awayTeam': match['awayTeam']['name'],
                        'date': match['utcDate'],
                        'status': match['status'],
                        'score': match.get('score', {})
                    }
                    matches_data.append(match_data)
        
        return jsonify({
            'success': True,
            'matches': matches_data,
            'count': len(matches_data)
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000)