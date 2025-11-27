from flask import Flask, request, jsonify, render_template
import requests
import json

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/get-gift', methods=['POST'])
def get_gift():
    try:
        data = request.json
        number = data['number']
        password = data['password']
        
        # الخطوة 1: الحصول على التوكن
        url = "https://mobile.vodafone.com.eg/auth/realms/vf-realm/protocol/openid-connect/token"
        
        payload = {
            'grant_type': "password",
            'username': number,
            'password': password,
            'client_secret': "95fd95fb-7489-4958-8ae6-d31a525cd20a",
            'client_id': "ana-vodafone-app"
        }

        headers = {
            'User-Agent': "okhttp/4.11.0",
            'Accept': "application/json, text/plain, */*",
            'Accept-Encoding': "gzip",
            'silentLogin': "false",
            'x-agent-operatingsystem': "13",
            'clientId': "AnaVodafoneAndroid",
            'Accept-Language': "ar",
            'x-agent-device': "Xiaomi 21061119AG",
            'x-agent-version': "2025.11.1",
            'x-agent-build': "946",
            'digitalId': "28RI9U7IINOOB"
        }

        response = requests.post(url, data=payload, headers=headers)
        
        try:
            tok = response.json()['access_token']
        except:
            return jsonify({'message': 'رقم الهاتف أو كلمة المرور خطأ'})

        # الخطوة 2: طلب الهدية
        url = "https://web.vodafone.com.eg/services/dxl/promo/promotion"

        payload = {
            "@type": "Promo",
            "channel": {
                "id": "1"
            },
            "context": {
                "type": "youtubePromo"
            },
            "pattern": [
                {
                    "characteristics": [
                        {
                            "name": "param1",
                            "value": "6"
                        },
                        {
                            "name": "param2",
                            "value": 1
                        }
                    ]
                }
            ]
        }

        headers = {
            'User-Agent': "vodafoneandroid",
            'Accept': "application/json",
            'Accept-Encoding': "gzip, deflate, br, zstd",
            'Content-Type': "application/json",
            'sec-ch-ua-platform': "\"Android\"",
            'Authorization': f"Bearer {tok}",
            'Accept-Language': "AR",
            'msisdn': number,
            'sec-ch-ua': "\"Chromium\";v=\"142\", \"Android WebView\";v=\"142\", \"Not_A Brand\";v=\"99\"",
            'clientId': "WebsiteConsumer",
            'sec-ch-ua-mobile': "?1",
            'channel': "APP_PORTAL",
            'Origin': "https://web.vodafone.com.eg",
            'X-Requested-With': "com.emeint.android.myservices",
            'Sec-Fetch-Site': "same-origin",
            'Sec-Fetch-Mode': "cors",
            'Sec-Fetch-Dest': "empty",
        }

        response = requests.post(url, data=json.dumps(payload), headers=headers)

        try:
            fox_id = response.json()["id"]
            fox_mg = response.json()["characteristics"][0]["value"]
            fox_mg2 = response.json()["characteristics"][0]["value@type"]
        except:
            return jsonify({'message': 'لا يوجد لديك هدايا حاول بكره'})

        # الخطوة 3: تفعيل الهدية
        url = f"https://web.vodafone.com.eg/services/dxl/promo/promotion/{fox_id}"

        payload = {
            "@type": "Promo",
            "channel": {
                "id": "1"
            },
            "context": {
                "type": "youtubePromo"
            },
            "pattern": [
                {
                    "characteristics": [
                        {
                            "name": "shortCode",
                            "value": ""
                        }
                    ]
                }
            ]
        }

        headers = {
            'User-Agent': "vodafoneandroid",
            'Accept': "application/json",
            'Accept-Encoding': "gzip, deflate, br, zstd",
            'Content-Type': "application/json",
            'sec-ch-ua-platform': "\"Android\"",
            'Authorization': f"Bearer {tok}",
            'Accept-Language': "AR",
            'msisdn': number,
            'x-dtpc': "13$56456853_816h9vCDAHAMQPKIOPIKVMWFPEHCQRGCPJEVQP-0e0",
            'clientId': "WebsiteConsumer",
            'sec-ch-ua': "\"Chromium\";v=\"142\", \"Android WebView\";v=\"142\", \"Not_A Brand\";v=\"99\"",
            'sec-ch-ua-mobile': "?1",
            'channel': "APP_PORTAL",
            'Origin': "https://web.vodafone.com.eg",
            'X-Requested-With': "com.emeint.android.myservices",
            'Sec-Fetch-Site': "same-origin",
            'Sec-Fetch-Mode': "cors",
            'Sec-Fetch-Dest': "empty",
        }

        response = requests.patch(url, data=json.dumps(payload), headers=headers)
        
        if response.status_code == 204:
            return jsonify({'message': f'تم إرسال {fox_mg}{fox_mg2} ✓'})
        else:
            return jsonify({'message': 'حدث خطأ أثناء إضافة الهدية'})
            
    except Exception as e:
        return jsonify({'message': f'حدث خطأ: {str(e)}'})

if __name__ == '__main__':
    app.run(debug=True)