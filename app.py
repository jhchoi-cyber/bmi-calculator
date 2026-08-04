from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

def calculate_bmi_data(height_cm, weight_kg, gender='unspecified'):
    """
    BMI 및 관련 건강 지표 계산 함수
    height_cm: 키 (cm)
    weight_kg: 몸무게 (kg)
    """
    if height_cm <= 0 or weight_kg <= 0:
        raise ValueError("키와 몸무게는 0보다 커야 합니다.")
    
    height_m = height_cm / 100.0
    bmi = round(weight_kg / (height_m ** 2), 1)

    # 표준 체중 범위 (BMI 18.5 ~ 22.9)
    min_healthy_weight = round(18.5 * (height_m ** 2), 1)
    max_healthy_weight = round(22.9 * (height_m ** 2), 1)

    # 비만도 판정 및 색상/아이콘/팁 설정 (한국비만학회 기준)
    if bmi < 18.5:
        category = "저체중"
        category_code = "underweight"
        color = "#60a5fa" # Blue
        description = "체중이 정상 범위보다 적습니다. 균형 잡힌 영양 섭취와 근력 운동이 필요할 수 있습니다."
        tip = "단백질과 건강한 칼로리 섭취를 늘리고 근육량을 늘리는 균형 잡힌 식단을 권장합니다."
        percentage = min(max(int((bmi / 40.0) * 100), 5), 100)
    elif 18.5 <= bmi < 23.0:
        category = "정상 체중"
        category_code = "normal"
        color = "#34d399" # Emerald
        description = "아주 훌륭합니다! 건강한 체중 범위를 유지하고 계십니다."
        tip = "현재의 건강한 식습관과 규칙적인 운동 루틴을 꾸준히 유지해 주세요."
        percentage = min(max(int((bmi / 40.0) * 100), 5), 100)
    elif 23.0 <= bmi < 25.0:
        category = "비만 전단계 (과체중)"
        category_code = "overweight"
        color = "#fbbf24" # Amber
        description = "정상 상한을 약간 초과했습니다. 식단 조절과 유산소 운동으로 관리할 수 있습니다."
        tip = "당류 섭취를 줄이고 하루 30분 이상 가벼운 유산소 운동을 시작해 보세요."
        percentage = min(max(int((bmi / 40.0) * 100), 5), 100)
    elif 25.0 <= bmi < 30.0:
        category = "1단계 비만"
        category_code = "obesity-1"
        color = "#f97316" # Orange
        description = "체중 관리가 필요한 단계입니다. 생활 습관 개선을 적극 고려하세요."
        tip = "규칙적인 운동과 칼로리 조절을 병행하고, 야식 및 음주를 줄이는 것을 권장합니다."
        percentage = min(max(int((bmi / 40.0) * 100), 5), 100)
    elif 30.0 <= bmi < 35.0:
        category = "2단계 비만"
        category_code = "obesity-2"
        color = "#ef4444" # Red
        description = "건강 위험이 증가하는 고도 비만 단계입니다. 지속적인 관리가 중요합니다."
        tip = "전문가 또는 의사와 상의하여 체계적인 체중 감량 프로그램을 실행해 보세요."
        percentage = min(max(int((bmi / 40.0) * 100), 5), 100)
    else:
        category = "3단계 고도비만"
        category_code = "obesity-3"
        color = "#a855f7" # Purple
        description = "전문적인 건강 관리 및 치료적 접근이 권장되는 단계를 의미합니다."
        tip = "의학적 상담과 정밀 건강 검진을 받아보시는 것을 적극 추천드립니다."
        percentage = min(max(int((bmi / 40.0) * 100), 5), 100)

    # 체중 조절 필요량 (중앙값 20.7 기준)
    target_weight = round(20.7 * (height_m ** 2), 1)
    weight_diff = round(weight_kg - target_weight, 1)

    return {
        "height": height_cm,
        "weight": weight_kg,
        "bmi": bmi,
        "category": category,
        "category_code": category_code,
        "color": color,
        "description": description,
        "tip": tip,
        "min_healthy_weight": min_healthy_weight,
        "max_healthy_weight": max_healthy_weight,
        "target_weight": target_weight,
        "weight_diff": weight_diff,
        "percentage": percentage
    }

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    height_val = ""
    weight_val = ""

    if request.method == "POST":
        try:
            height_val = request.form.get("height", "").strip()
            weight_val = request.form.get("weight", "").strip()
            
            if not height_val or not weight_val:
                error = "키와 몸무게를 모두 입력해 주세요."
            else:
                height = float(height_val)
                weight = float(weight_val)
                result = calculate_bmi_data(height, weight)
        except ValueError as e:
            error = "올바른 숫자 형식의 키와 몸무게를 입력해 주세요."
        except Exception as e:
            error = f"오류가 발생했습니다: {str(e)}"

    return render_template("index.html", result=result, error=error, height=height_val, weight=weight_val)

@app.route("/api/bmi", methods=["POST"])
def api_bmi():
    try:
        data = request.get_json() or {}
        height = float(data.get("height", 0))
        weight = float(data.get("weight", 0))
        gender = data.get("gender", "unspecified")

        if height <= 0 or weight <= 0:
            return jsonify({"success": False, "error": "키와 몸무게는 0보다 큰 숫자여야 합니다."}), 400

        result = calculate_bmi_data(height, weight, gender)
        return jsonify({"success": True, "data": result})
    except (ValueError, TypeError):
        return jsonify({"success": False, "error": "올바른 숫자를 입력해 주세요."}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
