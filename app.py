import streamlit as st
import os
import pickle

# ----------------- จัดการเรื่องการสลับหน้า (Page State) -----------------
# Streamlit จำเป็นต้องใช้ session_state เพื่อสลับหน้าแบบไม่รีเซ็ตข้อมูล
if "page" not in st.session_state:
    st.session_state.page = "home"

# ----------------- ฐานข้อมูลอ้างอิงภูมิภาคและโภชนาการ -----------------
regions_map = {
    # ภาคเหนือ
    "เชียงใหม่": "เหนือ", "เชียงราย": "เหนือ", "แม่ฮ่องสอน": "เหนือ", "พะเยา": "เหนือ", "น่าน": "เหนือ",
    "แพร่": "เหนือ", "ลำปาง": "เหนือ", "ลำพูน": "เหนือ", "อุตรดิตถ์": "เหนือ", "ตาก": "เหนือ",
    "สุโขทัย": "เหนือ", "พิษณุโลก": "เหนือ", "พิจิตร": "เหนือ", "กำแพงเพชร": "เหนือ", "เพชรบูรณ์": "เหนือ",
    # ภาคอีสาน
    "นครราชสีมา": "อีสาน", "บุรีรัมย์": "อีสาน", "สุรินทร์": "อีสาน", "ศรีสะเกษ": "อีสาน", "อุบลราชธานี": "อีสาน",
    "ยโสธร": "อีสาน", "ชัยภูมิ": "อีสาน", "อำนาจเจริญ": "อีสาน", "บึงกาฬ": "อีสาน", "หนองบัวลำภู": "อีสาน",
    "ขอนแก่น": "อีสาน", "อุดรธานี": "อีสาน", "เลย": "อีสาน", "หนองคาย": "อีสาน", "มหาสารคาม": "อีสาน",
    "ร้อยเอ็ด": "อีสาน", "กาฬสินธุ์": "อีสาน", "สกลนคร": "อีสาน", "นครพนม": "อีสาน", "มุกดาหาร": "อีสาน",
    # ภาคใต้
    "นครศรีธรรมราช": "ใต้", "กระบี่": "ใต้", "พังงา": "ใต้", "ภูเก็ต": "ใต้", "สุราษฎร์ธานี": "ใต้",
    "ระนอง": "ใต้", "ชุมพร": "ใต้", "สงขลา": "ใต้", "สตูล": "ใต้", "ตรัง": "ใต้",
    "พัทลุง": "ใต้", "ปัตตานี": "ใต้", "ยะลา": "ใต้", "นราธิวาส": "ใต้",
    # ภาคกลาง (ครอบคลุมตะวันออกและตะวันตก)
    "กรุงเทพมหานคร": "กลาง", "สมุทรปราการ": "กลาง", "นนทบุรี": "กลาง", "ปทุมธานี": "กลาง", "พระนครศรีอยุธยา": "กลาง",
    "อ่างทอง": "กลาง", "ลพบุรี": "กลาง", "สิงห์บุรี": "กลาง", "ชัยนาท": "กลาง", "สระบุรี": "กลาง",
    "ชลบุรี": "กลาง", "ระยอง": "กลาง", "จันทบุรี": "กลาง", "ตราด": "กลาง", "ฉะเชิงเทรา": "กลาง",
    "ปราจีนบุรี": "กลาง", "นครนายก": "กลาง", "สระแก้ว": "กลาง", "นครปฐม": "กลาง", "สมุทรสาคร": "กลาง",
    "สมุทรสงคราม": "กลาง", "ราชบุรี": "กลาง", "สุพรรณบุรี": "กลาง", "กาญจนบุรี": "กลาง", "เพชรบุรี": "กลาง",
    "ประจวบคีรีขันธ์": "กลาง", "อุทัยธานี": "กลาง", "นครสวรรค์": "กลาง"
}

advice_db = {
    "เหนือ": {
         "Negative": {
             "behavior": "✅ **แนวทางสุขภาพ ทานแบบสบายใจ:**\nสุขภาพคุณดีมาก! อ้างอิงตามหลักโภชนาการ สสส. คุณสามารถทานอาหารเหนือได้ตามปกติ แต่ควรยึดหลัก **จานสุขภาพ 2:1:1** (ผักครึ่งจาน ข้าวและเนื้อสัตว์อย่างละนิด) เน้นเพิ่มกิจกรรมขยับร่างกาย",
             "food": "🌿 **อาหารท้องถิ่นหาทานง่าย:**\n- **ดีมาก:** ลาบคั่วหรือยำจิ้นไก่ (เน้นแกล้มผักสดเยอะๆ), น้ำพริกหนุ่ม/น้ำพริกตาแดงจิ้มผักต้ม\n- **เพลาๆ ลงหน่อย:** แกงฮังเล (ไขมันสูง) ทานแบบนานๆ ทีได้",
         },
         "Positive": {
             "behavior": "🚨 **แนวทางชะลอโรคเบาหวาน (ฉุกเฉิน):**\nแนวทางกรมอนามัยแนะนำให้คุณ ควบคุมคาร์โบไฮเดรตและน้ำตาลเด็ดขาด เลี่ยงการทานข้าวเหนียวเป็นหลัก (เพราะเปลี่ยนเป็นน้ำตาลในเลือดเร็วมาก) เปลี่ยนมาทานข้าวกล้อง และลด หวาน/มัน/เค็ม ลงอย่างน้อย 50%",
             "food": "🌿 **เมนูพื้นถิ่นทางรอด:**\n- **เมนูฟลูพาวเวอร์:** แกงแคไก่ (ผักหลากชนิดช่วยชะลอการตูดซึมน้ำตาลได้เยี่ยม), แกงโฮะ (ตักแต่น้อยเพราะวุ้นเส้นคือคาร์โบไฮเดรต)\n- **ห้ามเด็ดขาดช่วงนี้:** ข้าวซอย (กะทิและเส้น), น้ำกระเจี๊ยบ/ลำไย รถเข็น (น้ำตาลเพียวๆ)"
         }
    },
    "อีสาน": {
         "Negative": {
             "behavior": "✅ **แนวทางสุขภาพ ทานแบบสบายใจ:**\nคุณดูแลตัวเองได้ดีเยี่ยม! อาหารอีสานพื้นบ้านโดยธรรมชาตินั้นดีต่อสุขภาพอยู่แล้ว แต่ข้อควรระวังหลักตามหลัก สสส. คือ 'โซเดียม' จากปลาร้าและเครื่องหมักดอง",
             "food": "🌶️ **อาหารท้องถิ่นหาทานง่าย:**\n- **ดีมาก:** ส้มตำไทย/ตำลาว รสไม่จัดมาก (เสริมด้วยไข่ต้มเพื่อเพิ่มโปรตีน), แกงเห็ดรวม\n- **เพลาๆ ลงหน่อย:** ลดปริมาณการปั้นข้าวเหนียวแต่ละมื้อลงนิดนึง"
         },
         "Positive": {
             "behavior": "🚨 **แนวทางชะลอโรคเบาหวาน (ฉุกเฉิน):**\nคนอีสานมักมีปัญหาเบาหวานจาก 'ข้าวเหนียว' งานวิจัยหลายชิ้นยืนยันว่าข้าวเหนียวส่งผลให้น้ำตาลในเลือดพุ่งปรี๊ด (High Glycemic Index) คุณต้องจำกัดปริมาณกินข้าวเหนียวให้รัดกุม 1 ปั้นเล็กต่อมื้อ แล้วยัดโปรตีนแทน",
             "food": "🌶️ **เมนูพื้นถิ่นทางรอด:**\n- **เมนูฟลูพาวเวอร์:** อ่อมปลา/อ่อมไก่ใบแมงลัก (ไร้กะทิ โปรตีนสูง), ซุปมะเขือ\n- **ห้ามเด็ดขาดช่วงนี้:** ขนมจีนน้ำยา (แป้งซ้อนแป้ง), การกินข้าวเหนียวร่วมกับผลไม้หวานเช่นแตงโม"
         }
    },
    "กลาง": {
         "Negative": {
             "behavior": "✅ **แนวทางสุขภาพ ทานแบบสบายใจ:**\nสุขภาพอยู่ในเกณฑ์ดี! อาหารภาคกลางมักอุดมไปด้วยกะทิและน้ำตาลโตนด อ้างอิงจากหลัก สสส. ถ้าไม่ได้ทานแกงกะทิมันย่องทุกมื้อ ก็ถือว่าผ่านเกณฑ์สบายๆ ครับ",
             "food": "🥘 **อาหารท้องถิ่นหาทานง่าย:**\n- **ดีมาก:** ต้มโคล้ง, แกงป่าปลากราย (ไม่มีกะทิแถมได้สมุนไพรเผาผลาญไขมัน), น้ำพริกปลาทู\n- **เพลาๆ ลงหน่อย:** แกงเขียวหวาน, หมูหวาน, ทองหยิบทองหยอด"
         },
         "Positive": {
             "behavior": "🚨 **แนวทางชะลอโรคเบาหวาน (ฉุกเฉิน):**\nภาคกลางคือดงอาหารรสนวล (หวานและมัน) คำแนะนำทางการแพทย์คือ งดแกงกะทิทุกชนิด งดทอดน้ำมันท่วม และหันมากินโปรตีนจากปลาในพื้นที่",
             "food": "🥘 **เมนูพื้นถิ่นทางรอด:**\n- **เมนูฟลูพาวเวอร์:** แกงส้มไข่ปลาเรียวเซียว/แกงส้มผักกะเฉด (วิตามินซีสูง และน้ำตาลต่ำ), ปลาทอดน้ำปลา (ทานเนื้อปลา), ยำวุ้นเส้น (ไม่ใส่น้ำเชื่อม)\n- **ห้ามเด็ดขาดช่วงนี้:** พะแนง, มัสมั่น, ขนมชั้น และเครื่องดื่มหวานเจี๊ยบหน้าปากซอย"
         }
    },
    "ใต้": {
         "Negative": {
             "behavior": "✅ **แนวทางสุขภาพ ทานแบบสบายใจ:**\nฟิตมาก! อาหารใต้ขึ้นชื่อเรื่อง 'สมุนไพรล้วนๆ' ซึ่งดีต่อการควบคุมน้ำตาลอยู่แล้ว (เช่น ขมิ้นชัน) แต่ก็มีข้อควรระวังกระทรวงสาธารณสุขคือ อาหารใต้มักมีรส 'เค็มจัด' ซ่อนอยู่",
             "food": "🐟 **อาหารท้องถิ่นหาทานง่าย:**\n- **ดีมาก:** แกงส้มปักษ์ใต้ (แกงเหลือง), คั่วกลิ้งเนื้อ/หมู (คู่ผักเหนาะเยอะๆ ทานแบบจานสุขภาพ 2:1:1)\n- **เพลาๆ ลงหน่อย:** ไก่สะเต๊ะ (ติดมัน), โรตีน้ำแกง"
         },
         "Positive": {
             "behavior": "🚨 **แนวทางชะลอโรคเบาหวาน (ฉุกเฉิน):**\nคนมีความเสี่ยงเบาหวานต้องใช้หลักการโภชนาการ 'ดับเบิ้ลผัก' โชคดีที่ภาคใต้มีวัฒนธรรมกินผักแกล้ม (ผักเหนาะ) ให้ใช้โอกาสนี้ทานผักให้จุกไปเลยครึ่งจาน เพื่อขัดขวางการถูกดูดซึมของน้ำตาล",
             "food": "🐟 **เมนูพื้นถิ่นทางรอด:**\n- **เมนูฟลูพาวเวอร์:** แกงไตปลา (ทานแต่เนื้อและผัก อย่าซดน้ำเพราะเค็ม), น้ำพริกกะปิหยำใส่กุ้งสด\n- **ห้ามเด็ดขาดช่วงนี้:** ข้าวยำ (ถ้าราดน้ำบูดูชุ่มและใส่น้ำตาลเยอะ), ชาชัก (ตัวร้ายทำลายตับอ่อน!)"
         }
    }
}


# ----------------- ตั้งค่าหน้าเว็บหลัก -----------------
st.set_page_config(page_title="เช็คความเสี่ยงเบาหวาน", page_icon="🩺", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Kanit:wght@300;400;600&display=swap');
html, body, [class*="css"]  { font-family: 'Kanit', sans-serif; }
div.stButton > button:first-child {
    background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 99%, #fecfef 100%);
    color: #4a4a4a; font-weight: 600; border: none; border-radius: 30px;
    padding: 10px 24px; box-shadow: 0 4px 15px rgba(255, 154, 158, 0.4); transition: all 0.3s ease;
}
div.stButton > button:first-child:hover {
    transform: translateY(-2px); box-shadow: 0 6px 20px rgba(255, 154, 158, 0.6);
}
.big-font { font-size: 2.5rem !important; color: #ff6b6b; font-weight: 700; text-align: center; margin-bottom: 0px; }
.subtitle { text-align: center; color: #7f8c8d; font-size: 1.1rem; margin-bottom: 30px; }
</style>
""", unsafe_allow_html=True)

# ==========================================================
# หน้าที่ 1: หน้าแบบประเมิน (Home Page)
# ==========================================================
if st.session_state.page == "home":
    st.markdown('<p class="big-font">🩺 เช็คความเสี่ยงเบาหวาน</p>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">ลองมาคัดกรองเบาหวานกันหน่อย ตอบตามจริงน่า ไม่ต้องกังวล เดี๋ยวเราช่วยวิเคราะห์ให้เอง! ✨</p>', unsafe_allow_html=True)

    st.write("---")
    st.subheader("👧👦 ข้อมูลพื้นฐาน")

    col_top1, col_top2 = st.columns(2)
    with col_top1:
        age_in = st.slider("🎂 ปีนี้อายุกี่ขวบแล้ว?", min_value=1, max_value=100, value=30)
    with col_top2:
        gender_in = st.segmented_control("🚻 เพศของคุณ:", ["ผู้ชาย 👦", "ผู้หญิง 👧"], default="ผู้ชาย 👦")

    province_list = list(regions_map.keys())
    province_list.sort()
    province_in = st.selectbox("📍 คุณอาศัยอยู่จังหวัดไหน? (เพื่อคำแนะนำการกินอาหารถิ่น)", province_list)

    st.write("---")
    st.subheader("🩺 สังเกตอาการตัวเองช่วงนี้หน่อยซิ")
    st.caption("เลือกให้ตรงกับตัวเองที่สุดนะ")

    ans_choices = ["ไม่มีเลย ❌", "มีอาการนี้เลย 🚨"]

    col_a, col_b = st.columns(2)
    with col_a:
        with st.container(border=True):
            polyuria_in = st.segmented_control("🚽 ปัสสาวะบ่อยผิดปกติไหม?", ans_choices, default=ans_choices[0]) or ans_choices[0]
        with st.container(border=True):
            polydipsia_in = st.segmented_control("💧 กระหายน้ำบ่อยป่าว (น้ำไม่พอ)?", ans_choices, default=ans_choices[0]) or ans_choices[0]
        with st.container(border=True):
            sudden_weight_loss_in = st.segmented_control("📉 น้ำหนักลดฮวบฮาบแบบงง ๆ?", ans_choices, default=ans_choices[0]) or ans_choices[0]
        with st.container(border=True):
            weakness_in = st.segmented_control("🔋 รู้สึกอ่อนเพลีย ไม่มีแรงบ่อยป่าว?", ans_choices, default=ans_choices[0]) or ans_choices[0]
        with st.container(border=True):
            polyphagia_in = st.segmented_control("🍔 หิวบ่อย กินจุบกินจิบไหม?", ans_choices, default=ans_choices[0]) or ans_choices[0]
        with st.container(border=True):
            genital_thrush_in = st.segmented_control("🦠 คันหรือติดเชื้อบริเวณจุดซ่อนเร้น?", ans_choices, default=ans_choices[0]) or ans_choices[0]
        with st.container(border=True):
            visual_blurring_in = st.segmented_control("👁️ ตามัว ๆ มองอะไรไม่ค่อยชัด?", ans_choices, default=ans_choices[0]) or ans_choices[0]

    with col_b:
        with st.container(border=True):
            itching_in = st.segmented_control("🦟 คันตามตัวยุบยิบ ๆ บ่อยไหม?", ans_choices, default=ans_choices[0]) or ans_choices[0]
        with st.container(border=True):
            irritability_in = st.segmented_control("😤 หงุดหงิดง่าย เหวี่ยงเก่งไหม?", ans_choices, default=ans_choices[0]) or ans_choices[0]
        with st.container(border=True):
            delayed_healing_in = st.segmented_control("🩹 เวลาเป็นแผล แผลหายช้าปกติไหม?", ans_choices, default=ans_choices[0]) or ans_choices[0]
        with st.container(border=True):
            partial_paresis_in = st.segmented_control("🦵 มีอาการชา ๆ หรืออ่อนแรงบางส่วน?", ans_choices, default=ans_choices[0]) or ans_choices[0]
        with st.container(border=True):
            muscle_stiffness_in = st.segmented_control("🧍 ตื่นเช้ามาปวดเมื่อยตึงกล้ามเนื้อ?", ans_choices, default=ans_choices[0]) or ans_choices[0]
        with st.container(border=True):
            alopecia_in = st.segmented_control("💇 ผมร่วงเยอะกว่าปกติไหม?", ans_choices, default=ans_choices[0]) or ans_choices[0]
        with st.container(border=True):
            obesity_in = st.segmented_control("⚖️ คิดว่าตัวเองอยู่ในเกณฑ์อ้วนป่าว?", ans_choices, default=ans_choices[0]) or ans_choices[0]

    st.write("---")
    
    # เมื่อกดปุ่ม จะทำการวิเคราะห์ แล้วเก็บข้อมูล ส่งไปหน้า 2
    submit_button = st.button("✨ ทำนายกันเลย! ✨", use_container_width=True)
    if submit_button:
        model_path = 'orange_model.pkcls'
        if not os.path.exists(model_path):
            st.warning("⚠️ ไม่เจอไฟล์โมเดลสมองกล `orange_model.pkcls` เลยอ่ะ ลองเช็คโฟลเดอร์ดูน้า 🤖")
        else:
            try:
                import Orange
                with open(model_path, "rb") as f:
                    model = pickle.load(f)
                
                # รวบรวมข้อมูล
                feature_dict = {
                    "age": float(age_in),
                    "gender": gender_in,              
                    "polyuria": polyuria_in,          
                    "polydipsia": polydipsia_in,      
                    "sudden weight loss": sudden_weight_loss_in,
                    "weakness": weakness_in,          
                    "polyphagia": polyphagia_in,      
                    "genital thrush": genital_thrush_in,
                    "visual blurring": visual_blurring_in,
                    "itching": itching_in,            
                    "irritability": irritability_in,  
                    "delayed healing": delayed_healing_in,
                    "partial paresis": partial_paresis_in,
                    "muscle stiffness": muscle_stiffness_in,
                    "alopecia": alopecia_in,          
                    "obesity": obesity_in             
                }
                
                domain = model.domain
                instance = Orange.data.Instance(domain)
                
                for attr in domain.attributes:
                    attr_name = attr.name.lower().strip()
                    if attr_name in feature_dict:
                        instance[attr] = feature_dict[attr_name]
                        continue
                    if "=" in attr_name:
                        base, expected_val = attr_name.split("=", 1)
                        for k, v in feature_dict.items():
                            if k.replace(" ", "_") == base:
                                val_str = str(v).lower()
                                if "ไม่มี" in val_str or "no" in val_str or "❌" in val_str:
                                    user_val = "0"
                                elif "มี" in val_str or "yes" in val_str or "🚨" in val_str:
                                    user_val = "1"
                                elif "ชาย" in val_str or "male" in val_str:
                                    user_val = "male"
                                elif "หญิง" in val_str or "female" in val_str:
                                    user_val = "female"
                                else:
                                    user_val = val_str
                                
                                if user_val == expected_val.lower():
                                    instance[attr] = 1.0
                                else:
                                    instance[attr] = 0.0
                                break
                
                # จับผลลัพธ์
                pred = model(instance)
                try: pred_idx = int(pred[0])
                except (TypeError, IndexError): pred_idx = int(pred)
                predicted_class = domain.class_var.values[pred_idx]
                
                is_risk = False
                if str(predicted_class).lower() == "positive" or str(predicted_class) == "1" or str(predicted_class).lower() == "yes":
                    is_risk = True
                
                # --- เก็บผลลัพธ์ลงกระเป๋าหน่วยความจำ (Session State) แล้วสั่งสลับหน้า ---
                st.session_state.is_risk = is_risk
                st.session_state.province = province_in
                st.session_state.page = "result" 
                st.rerun() # สั่งรีเฟรชหน้าต่างเพื่อให้ไปเข้าเงื่อนไข else ข้างล่าง

            except Exception as e:
                st.error(f"❌ อุ้ย! โมเดลมีปัญหานิดหน่อย: {e}")

# ==========================================================
# หน้าที่ 2: หน้าแสดงผลลัพธ์ (Result Page)
# ==========================================================
elif st.session_state.page == "result":
    st.markdown('<p class="big-font">แจ้งผลการประเมินของคุณ</p>', unsafe_allow_html=True)
    st.write("---")
    
    # 1. แสดงผลความเสี่ยง
    is_risk = st.session_state.is_risk
    if is_risk:
        st.error("### 🚨 ทรงอย่างแบดด! มีความเสี่ยงเบาหวานอยู่นะ")
        st.write("อาการที่เล่ามาค่อนข้างเข้าข่ายเลยทีเดียว แนะนำให้ลองงดของหวานแล้วแวะไปเจาะเลือดที่โรงพยาบาลตรวจดูก็ดีน้า เป็นห่วง! 🥺")
    else:
        st.balloons()
        st.success("### 🎉 ชิลๆ เลย! ฟันธงว่าความเสี่ยงต่ำ")
        st.write("สุขภาพยังโอเคอยู่! แต่ก็อย่าประมาทล่ะ กินหวานแต่น้อย ออกกำลังกายเยอะๆ นะจ๊ะ 🏃‍♂️💖")

    # 2. แสดงคำแนะนำตามภูมิภาค
    province = st.session_state.province
    user_region = regions_map[province]
    risk_key = "Positive" if is_risk else "Negative"
    regional_advice = advice_db[user_region][risk_key]
    
    st.write("---")
    st.markdown(f"### 📍 คำแนะนำลักชัวรี่เฉพาะคน **จังหวัด{province}** (สไตล์อาหารภาค{user_region})")
    st.success("💡 **อ้างอิงข้อมูลวิชาการ:** อิงตามแนวทาง **'จานสุขภาพ 2:1:1' โดยสำนักงานกองทุนสนับสนุนการสร้างเสริมสุขภาพ (สสส.) และกรมอนามัย** เพื่อการจัดการน้ำตาลด้วยอาหารท้องถิ่น")
    
    st.info(regional_advice["behavior"])
    st.warning(regional_advice["food"])
    
    st.write("---")
    
    # 3. ปุ่มกลับไปหน้าแรก (ตรวจคนอื่นต่อ)
    if st.button("⬅️ กลับไปทำแบบประเมินใหม่", use_container_width=True):
        st.session_state.page = "home"
        st.rerun()