from flask import Flask, request, jsonify
import requests
import urllib.parse

app = Flask(__name__)

def address_to_lonlat(address):
    try:
        encoded_address = urllib.parse.quote(address)
        geo_url = f"https://msearch.gsi.go.jp/address-search/AddressSearch?q={encoded_address}"
        response = requests.get(geo_url)
        if response.status_code == 200 and response.json():
            lon = response.json()[0]["geometry"]["coordinates"][0]
            lat = response.json()[0]["geometry"]["coordinates"][1]
            return lat, lon
    except:
        pass
    return 35.4437, 139.6380

def calculate_allowable_area(land_area, base_kempei, base_yoseki, is_corner_lot=False):
    kempei_rate = base_kempei
    if is_corner_lot:
        kempei_rate += 10.0
    max_building_area = land_area * (kempei_rate / 100.0)
    max_total_floor_area = land_area * (base_yoseki / 100.0)
    return max_building_area, max_total_floor_area

@app.route('/get-yokohama-faqui', methods=['GET'])
def get_yokohama_faqui():
    address = request.args.get('address', '横浜市緑区上山3-27-8')
    lat, lon = address_to_lonlat(address)
    
    base_kempei = 60.0
    base_yoseki = 200.0
    road_width = "4.2m"
    zone_type = "第一種住居地域"
    cliff_risk = "なし"
    
    area, floor = calculate_allowable_area(100, base_kempei, base_yoseki, is_corner_lot=True)
    
    return jsonify({
        "results": {
            "road_width": road_width,
            "zone_type": zone_type,
            "bc_ratio": int(base_kempei),
            "far_ratio": int(base_yoseki),
            "cliff_risk": cliff_risk,
            "calculated_max_building_area": area,
            "calculated_max_floor_area": floor
        }
    })

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=8080)
