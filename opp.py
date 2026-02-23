import streamlit as st
import pandas as pd
import os

# --- 설정 (파일 이름과 비밀번호) ---
DB_FILE = "data.csv"
ADMIN_PW = "1234"  # 본인이 사용할 관리자 비밀번호로 수정하세요.

st.set_page_config(page_title="진동시험 마운트 데이터베이스", layout="wide")

# --- 데이터 로드 함수 (한글 깨짐 및 파일 없음 에러 방지) ---
def load_data():
    if not os.path.exists(DB_FILE):
        # 파일이 없을 경우 빈 데이터프레임 생성 (컬럼명은 기존 파일 기준)
        columns = ["No.", "회사명", "장비명", "Size(W,H,D)(mm)", "중량 (kg)", 
                   "공진주파수(전/후,좌/우,상/하)", "마운트(Maker/Model)", 
                   "설치위치", "무게중심", "시험일자", "성적서번호"]
        return pd.DataFrame(columns=columns)
    
    try:
        # 1순위: utf-8-sig (한글 엑셀 표준)
        df = pd.read_csv(DB_FILE, encoding='utf-8-sig')
    except:
        # 2순위: cp949 (일반 한국어 윈도우 인코딩)
        df = pd.read_csv(DB_FILE, encoding='cp949')
    
    # 비어있는 행(Unnamed 등) 제거 및 클리닝
    df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
    return df

# --- 메인 화면 구성 ---
st.title("🔩 진동시험 마운트 자료 관리 시스템")

# 탭 메뉴 구성
tab_input, tab_admin = st.tabs(["📝 데이터 입력 (공용)", "🔒 데이터 조회 (관리자 전용)"])

# --- [TAB 1] 데이터 입력 (누구나 사용 가능) ---
with tab_input:
    st.subheader("새로운 시험 자료를 등록해 주세요")
    st.info("입력하신 자료는 DB에 실시간으로 저장되며, 관리자만 열람 가능합니다.")
    
    with st.form("input_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            com = st.text_input("회사명")
            dev = st.text_input("장비명")
            size = st.text_input("Size(W,H,D)(mm)")
            weight = st.text_input("중량 (kg)")
            loc = st.text_input("설치위치")
        with col2:
            freq = st.text_input("공진주파수(전/후,좌/우,상/하)")
            mount = st.text_input("마운트(Maker/Model)")
            cg = st.text_input("무게중심", value="X")
            date = st.text_input("시험일자 (예: 26.02.11)")
            report = st.text_input("성적서번호")
            
        submitted = st.form_submit_button("✅ 데이터 제출하기")
        
        if submitted:
            if not com or not dev:
                st.error("회사명과 장비명은 필수 입력 사항입니다.")
            else:
                df = load_data()
                # 새 데이터 행 생성
                new_no = len(df) + 1
                new_row = {
                    "No.": new_no, "회사명": com, "장비명": dev, "Size(W,H,D)(mm)": size,
                    "중량 (kg)": weight, "공진주파수(전/후,좌/우,상/하)": freq,
                    "마운트(Maker/Model)": mount, "설치위치": loc, "무게중심": cg,
                    "시험일자": date, "성적서번호": report
                }
                # 데이터 합치기 및 저장
                df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
                df.to_csv(DB_FILE, index=False, encoding='utf-8-sig')
                st.success(f"데이터가 성공적으로 저장되었습니다! (관리번호: {new_no})")

# --- [TAB 2] 데이터 조회 (관리자 비밀번호 필요) ---
with tab_admin:
    st.subheader("전체 데이터베이스 열람")
    admin_password = st.text_input("관리자 비밀번호를 입력하세요", type="password")
    
    if admin_password == ADMIN_PW:
        st.success("🔓 관리자 인증 성공")
        df = load_data()
        
        if not df.empty:
            st.write(f"현재 총 **{len(df)}**건의 데이터가 수집되었습니다.")
            
            # 간단한 검색 필터
            search = st.text_input("🔍 검색 (회사명 또는 장비명)")
            if search:
                df_display = df[df['회사명'].str.contains(search, na=False) | 
                                df['장비명'].str.contains(search, na=False)]
            else:
                df_display = df
            
            # 데이터 표 표시
            st.dataframe(df_display, use_container_width=True)
            
            # 엑셀(CSV) 다운로드 버튼
            csv_data = df.to_csv(index=False).encode('utf-8-sig')
            st.download_button(
                label="📥 전체 데이터 다운로드 (CSV)",
                data=csv_data,
                file_name="mount_total_data.csv",
                mime="text/csv"
            )
        else:
            st.info("현재 저장된 데이터가 없습니다.")
            
    elif admin_password != "":
        st.error("❌ 비밀번호가 틀렸습니다.")