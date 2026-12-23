import platform
import matplotlib.pyplot as plt
import streamlit as st

# 페이지 기본 설정
st.set_page_config(
    page_title="약물 복용 및 부작용 시뮬레이터", page_icon = "💊", layout = "centered"
)

plt.rcParams["axes.unicode_minus"] = False

system_name = platform.system()
if system_name == "Darwin":
    plt.rc("font", family="AppleGothic")
elif system_name == "Windows":
    plt.rc("font", family="Malgun Gothic")
else:
    plt.rc("font", family="NanumGothic")

drug_db = {
    "타이레놀": {"성분": "아세트아미노펜", "1정 함량": 500, "반감기": 2.0, "단위": "알"},
    "판피린티정": {"성분": "아세트아미노펜", "1정 함량": 300, "반감기": 2.0, "단위": "알"},
    "부루펜정": {"성분": "이부프로펜", "1정 함량": 400, "반감기": 2.0, "단위": "알"},
    "캐롤에프정": {"성분": "이부프로펜", "1정 함량": 200, "반감기": 2.0, "단위": "알"},
    "지르텍": {"성분": "세티리진", "1정 함량": 10, "반감기": 8.3, "단위": "알"},
    "세노바정": {"성분": "세티리진", "1정 함량": 10, "반감기": 8.3, "단위": "알"}
}

# 2. 성분별 1일 최대 권장량(성인 기준) 및 부작용 정보
ingredient_info = {
    "아세트아미노펜": {
        "최대 권장량": 4000,
        "부작용": "메스꺼움이나 발진"},
    "이부프로펜": {
        "최대 권장량": 1200,
        "부작용": "소화불량, 메스꺼움"},
    "세티리진": {
        "최대 권장량": 10,
        "부작용": "피로감, 입마름",
    }
}

st.title("💊 개인 맞춤형 약물 복용 및 부작용 시뮬레이터")
st.write("두 가지 약을 선택하고 복용 개수를 입력하면 **성분 중복 여부, 과다 복용 위험, 반감기 그래프와 해석**을 바로 보여줍니다.")

st.divider()

# 3. 사용자 입력
col1, col2 = st.columns(2)

with col1:
    drug1 = st.selectbox("첫 번째 약 선택", list(drug_db.keys()), index = 0)
    unit1 = drug_db[drug1]["단위"]
    count1 = st.number_input(f"'{drug1}' 복용 개수 ({unit1})", min_value=1, max_value=20, value=1)

with col2:
    drug2 = st.selectbox("두 번째 약 선택", list(drug_db.keys()), index = 2)
    unit2 = drug_db[drug2]["단위"]
    count2 = st.number_input(f"'{drug2}' 복용 개수 ({unit2})", min_value=1, max_value=20, value=1)

# 입력 값 분석 시작!
if st.button("분석 및 시뮬레이션 실행", type = "primary", use_container_width=True):
    st.divider()

    ing1 = drug_db[drug1]["성분"]
    dose1 = drug_db[drug1]["1정 함량"] * count1
    half1 = drug_db[drug1]["반감기"]

    ing2 = drug_db[drug2]["성분"]
    dose2 = drug_db[drug2]["1정 함량"] * count2
    half2 = drug_db[drug2]["반감기"]

    # 중복 복용 여부 확인하기
    if ing1 == ing2:
        st.error(f"🚨 **[주의] 성분 중복 복용!** 둘 다 **[{ing1}]** 성분입니다.")
    else:
        st.success(f"✅ **성분 중복 없음!**\n성분: [{ing1}] / [{ing2}]")

    # 성분별 총량 합산 및 권장량 초과 확인
    totals = {}
    totals[ing1] = totals.get(ing1, 0) + dose1
    totals[ing2] = totals.get(ing2, 0) + dose2

    for ing, total_dose in totals.items():
        max_dose = ingredient_info[ing]["최대 권장량"]
        st.write(f"• {ing} 총 복용량: {total_dose}mg (최대 권장량: {max_dose}mg)")
        if total_dose > max_dose:
            st.error(f"  ⚠️ [위험] {total_dose - max_dose}mg 초과! → 부작용: {ingredient_info[ing]['부작용']} ")
        else:
            st.info(" ✅ 안전한 복용량 범위입니다.")

    # 4. 반감기(지수 감소) 그래프 출력하기

    st.divider()
    st.subheader("📉 시간에 따른 체내 약물 잔여량 변화")

    hours = list(range(0,25))
    fig, ax = plt.subplots(figsize = (8, 4.5))

    for ing, total_dose in totals.items():
        if ing == ing1:
            hl = half1
        else:
            hl = half2
        
        remains = []
        for t in hours:
            val = total_dose * (0.5 ** (t / hl))
            remains.append(val)
        ax.plot(hours, remains, marker = "o", markersize = 3, label = f"{ing} (반감기 {hl}h)")

    ax.set_title("시간에 따른 체내 약물 잔여량 변화") # 그래프 제목
    ax.set_xlabel("복용 후 경과 시간 (시간)") # 가로축의 이름
    ax.set_ylabel("체내 잔여량 (mg)") # 세로축의 이름
    ax.grid(True, linestyle="--", alpha = 0.6) # 격자선 설정
    ax.legend() # 범례 표시

    st.pyplot(fig)

        # 5. 그래프 자동으로 해석해주기

    with st.expander("📖 그래프 쉽게 읽는 법 (클릭해서 보기)", expanded = True):
        st.markdown(
            """
            - **왼쪽 끝(0시간) 높이:** 내가 복용한 총 약의 양(mg) 입니다.
            - **선이 내려가는 속도:** 가파를수록 몸에서 빨리 빠져나가고, 완만할수록 오래 남습니다.
            - **오른쪽(시간 경과 후):** 다음 약을 먹기 전에 아직 몸속에 남아 있는 양입니다.
            """
        )
    st.markdown("### 💡 현재 결과 핵심 해석!")
    for ing, total_dose in totals.items():
        if ing == ing1:
            hl = half1
        else:
            hl = half2

        remain_8h = total_dose * (0.5 ** (8 / hl))
        remain_24h = total_dose* (0.5 ** (24 / hl))

        if hl <= 3.0:
            speed_msg = "비교적 빠르게 빠져나가는 편입니다."
        else:
            speed_msg = "몸에 오래 남으므로 다음 복용 시 특히 주의하세요"

        st.write(
            f"**• {ing} (반감기 {hl}시간) :** 8시간 뒤 약 '{remain_8h:.1f}mg', "
            f"24시간 뒤 약 '{remain_24h:.1f}mg' 남아 있습니다. \n➔*{speed_msg}*"
        )