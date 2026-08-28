from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.models.app_data import Activity, Facility, ScreenTranslationModel
from app.models.user import User
from app.core.security import get_password_hash

ACTIVITIES_DATA = [
    {"id": 1, "en": "Karate", "es": "Kárate", "pt": "Caratê", "ar": "كاراتيه", "ur": "کراٹے"},
    {"id": 2, "en": "Taekwondo", "es": "Taekwondo", "pt": "Taekwondo", "ar": "تايكوندو", "ur": "تائیکوانڈو"},
    {"id": 3, "en": "Brazilian Jiu-Jitsu (BJJ)", "es": "Jiu-Jitsu Brasileño", "pt": "Jiu-Jitsu Brasileiro", "ar": "جيو جيتسو برازيلية", "ur": "برازیلین جیو جتسو"},
    {"id": 4, "en": "Muay Thai", "es": "Muay Thai", "pt": "Muay Thai", "ar": "مواي تاي", "ur": "موئے تھائی"},
    {"id": 5, "en": "Judo", "es": "Judo", "pt": "Judô", "ar": "جودو", "ur": "جوڈو"},
    {"id": 6, "en": "Boxing", "es": "Boxeo", "pt": "Boxe", "ar": "ملاكمة", "ur": "باکسنگ"},
    {"id": 7, "en": "Kickboxing", "es": "Kickboxing", "pt": "Kickboxing", "ar": "كيك بوكسينغ", "ur": "کک باکسنگ"},
    {"id": 8, "en": "Mixed Martial Arts (MMA)", "es": "Artes Marciales Mixtas", "pt": "Artes Marciais Mistas", "ar": "فنون القتال المختلطة", "ur": "مکسڈ مارشل آرٹس"},
    {"id": 9, "en": "Kung Fu", "es": "Kung Fu", "pt": "Kung Fu", "ar": "كونغ فو", "ur": "کنگ فو"},
    {"id": 10, "en": "Krav Maga", "es": "Krav Magá", "pt": "Krav Magá", "ar": "كراف ماغا", "ur": "کراف ماگا"},
]

FACILITIES_DATA = [
    {"id": 1, "en": "Padded Training Mats", "es": "Tatami Acolchado", "pt": "Tatamis Acolchoados", "ar": "حصير تدريب مبطن", "ur": "پیڈڈ ٹریننگ میٹس"},
    {"id": 2, "en": "Heavy Punching Bags", "es": "Sacos de Boxeo Pesados", "pt": "Sacos de Pancada Pesados", "ar": "أكياس ملاكمة ثقيلة", "ur": "ہیوی پنچنگ بیگز"},
    {"id": 3, "en": "Boxing / Sparring Ring", "es": "Ring de Boxeo / Sparring", "pt": "Ringue de Boxe", "ar": "حلبة ملاكمة", "ur": "باکسنگ رنگ"},
    {"id": 4, "en": "Octagon Cage", "es": "Jaula de Octágono", "pt": "Jaula Octógono", "ar": "قفص القتال", "ur": "آکٹاگون کیج"},
    {"id": 5, "en": "Locker Rooms & Showers", "es": "Vestuarios y Duchas", "pt": "Vestiários e Chuveiros", "ar": "غرف تبديل الملابس ودش", "ur": "لاکر رومز اور شاورز"},
    {"id": 6, "en": "Strength & Conditioning Area", "es": "Área de Fuerza y Acondicionamiento", "pt": "Área de Musculação", "ar": "منطقة لياقة بدنية", "ur": "طاقت اور کنڈیشنگ کا شعبہ"},
    {"id": 7, "en": "Pro Shop & Uniforms", "es": "Tienda Oficial y Uniformes", "pt": "Loja Pro e Uniformes", "ar": "متجر المعدات والملابس", "ur": "پرو شاپ اور یونیفارمز"},
    {"id": 8, "en": "Free Parking", "es": "Aparcamiento Gratuito", "pt": "Estacionamento Gratuito", "ar": "موقف سيارات مجاني", "ur": "مفت پارکنگ"},
    {"id": 9, "en": "Spectator Seating Area", "es": "Área de Espectadores", "pt": "Área de Espectadores", "ar": "منطقة جلوس المتفرجين", "ur": "تماشائیوں کے بیٹھنے کی جگہ"},
    {"id": 10, "en": "Air Conditioned Dojo", "es": "Dojo Climatizado", "pt": "Dojo Climatizado", "ar": "دوجو مكيف", "ur": "ایئر کنڈیشنڈ ڈوجو"},
]

TRANSLATIONS_DATA = [
    # Login Screen
    {"screenName": "loginScreen", "labelKey": "title", "en": "Welcome Back", "es": "Bienvenido de Nuevo", "pt": "Bem-vindo de Volta", "ar": "مرحباً بعودتك", "ur": "خوش آمدید"},
    {"screenName": "loginScreen", "labelKey": "subtitle", "en": "Please enter your details to sign in", "es": "Por favor ingrese sus datos", "pt": "Por favor, insira seus dados", "ar": "الرجاء إدخال بياناتك للدخول", "ur": "براہ کرم سائن ان کرنے کے لیے اپنی تفصیلات درج کریں"},
    {"screenName": "loginScreen", "labelKey": "emailFieldTitle", "en": "Email Address", "es": "Correo Electrónico", "pt": "Endereço de Email", "ar": "البريد الإلكتروني", "ur": "ای میل ایڈریس"},
    {"screenName": "loginScreen", "labelKey": "emailFieldPlaceholder", "en": "Enter your email address", "es": "Ingrese su correo", "pt": "Digite seu email", "ar": "أدخل بريدك الإلكتروني", "ur": "اپنا ای میل درج کریں"},
    {"screenName": "loginScreen", "labelKey": "passcodeFieldTitle", "en": "Password", "es": "Contraseña", "pt": "Senha", "ar": "كلمة المرور", "ur": "پاس ورڈ"},
    {"screenName": "loginScreen", "labelKey": "passcodeFieldPlaceholder", "en": "Enter password", "es": "Ingrese contraseña", "pt": "Digite a senha", "ar": "أدخل كلمة المرور", "ur": "پاس ورڈ درج کریں"},
    {"screenName": "loginScreen", "labelKey": "rememberMe", "en": "Remember Me", "es": "Recordarme", "pt": "Lembrar de Mim", "ar": "تذكرني", "ur": "مجھے یاد رکھیں"},
    {"screenName": "loginScreen", "labelKey": "forgotPassword", "en": "Forgot Password?", "es": "¿Olvidaste tu contraseña?", "pt": "Esqueceu sua senha?", "ar": "هل نسيت كلمة المرور؟", "ur": "پاس ورڈ بھول گئے؟"},
    {"screenName": "loginScreen", "labelKey": "loginButton", "en": "Sign In", "es": "Iniciar Sesión", "pt": "Entrar", "ar": "تسجيل الدخول", "ur": "سائن ان کریں"},
    {"screenName": "loginScreen", "labelKey": "or", "en": "OR", "es": "O", "pt": "OU", "ar": "أو", "ur": "یا"},
    {"screenName": "loginScreen", "labelKey": "register", "en": "Don't have an account?", "es": "¿No tienes una cuenta?", "pt": "Não tem uma conta?", "ar": "ليس لديك حساب؟", "ur": "کیا آپ کا اکاؤنٹ نہیں ہے؟"},
    {"screenName": "loginScreen", "labelKey": "registerAccount", "en": "Sign Up", "es": "Registrarse", "pt": "Cadastre-se", "ar": "إنشاء حساب", "ur": "سائن اپ کریں"},

    # Register Screen
    {"screenName": "registerScreen", "labelKey": "title", "en": "Create Your Account", "es": "Crea Tu Cuenta", "pt": "Crie Sua Conta", "ar": "إنشاء حسابك", "ur": "اپنا اکاؤنٹ بنائیں"},
    {"screenName": "registerScreen", "labelKey": "firstNameFieldTitle", "en": "First Name", "es": "Nombre", "pt": "Primeiro Nome", "ar": "الاسم الأول", "ur": "پہلا نام"},
    {"screenName": "registerScreen", "labelKey": "firstNameFieldPlaceholder", "en": "Enter your first name", "es": "Ingrese su nombre", "pt": "Digite seu primeiro nome", "ar": "أدخل اسمك الأول", "ur": "اپنا پہلا نام درج کریں"},
    {"screenName": "registerScreen", "labelKey": "surNameFieldTitle", "en": "Last Name", "es": "Apellido", "pt": "Sobrenome", "ar": "اسم العائلة", "ur": "آخری نام"},
    {"screenName": "registerScreen", "labelKey": "surNameFieldPlaceholder", "en": "Enter your last name", "es": "Ingrese su apellido", "pt": "Digite seu sobrenome", "ar": "أدخل اسم العائلة", "ur": "اپنا آخری نام درج کریں"},
    {"screenName": "registerScreen", "labelKey": "emailFieldTitle", "en": "Email Address", "es": "Correo Electrónico", "pt": "Endereço de Email", "ar": "البريد الإلكتروني", "ur": "ای میل ایڈریس"},
    {"screenName": "registerScreen", "labelKey": "emailFieldPlaceholder", "en": "Enter your email address", "es": "Ingrese su correo", "pt": "Digite seu email", "ar": "أدخل بريدك الإلكتروني", "ur": "اپنا ای میل درج کریں"},
    {"screenName": "registerScreen", "labelKey": "mobileFieldTitle", "en": "Phone Number", "es": "Número de Teléfono", "pt": "Telefone", "ar": "رقم الهاتف", "ur": "فون نمبر"},
    {"screenName": "registerScreen", "labelKey": "mobileFieldPlaceholder", "en": "Enter phone number", "es": "Ingrese teléfono", "pt": "Digite telefone", "ar": "أدخل رقم الهاتف", "ur": "فون نمبر درج کریں"},
    {"screenName": "registerScreen", "labelKey": "passcodeFieldTitle", "en": "Password", "es": "Contraseña", "pt": "Senha", "ar": "كلمة المرور", "ur": "پاس ورڈ"},
    {"screenName": "registerScreen", "labelKey": "passcodeFieldPlaceholder", "en": "Enter password", "es": "Ingrese contraseña", "pt": "Digite a senha", "ar": "أدخل كلمة المرور", "ur": "پاس ورڈ درج کریں"},
    {"screenName": "registerScreen", "labelKey": "confrimPasscodeFieldTitle", "en": "Confirm Password", "es": "Confirmar Contraseña", "pt": "Confirmar Senha", "ar": "تأكيد كلمة المرور", "ur": "پاس ورڈ کی تصدیق کریں"},
    {"screenName": "registerScreen", "labelKey": "confrimPasscodeFieldPlaceholder", "en": "Re-enter password", "es": "Reingrese contraseña", "pt": "Redigite a senha", "ar": "أعد إدخال كلمة المرور", "ur": "دوبارہ پاس ورڈ درج کریں"},
    {"screenName": "registerScreen", "labelKey": "registerButton", "en": "Sign Up", "es": "Registrarse", "pt": "Registrar", "ar": "تسجيل", "ur": "سائن اپ"},
    {"screenName": "registerScreen", "labelKey": "login", "en": "Already have an account?", "es": "¿Ya tienes una cuenta?", "pt": "Já tem uma conta?", "ar": "هل لديك حساب بالفعل؟", "ur": "کیا آپ کا پہلے سے اکاؤنٹ ہے؟"},
    {"screenName": "registerScreen", "labelKey": "loginAccount", "en": "Sign In", "es": "Iniciar Sesión", "pt": "Entrar", "ar": "تسجيل الدخول", "ur": "لاگ ان کریں"},
    {"screenName": "registerScreen", "labelKey": "rememberMe", "en": "Remember Me", "es": "Recordarme", "pt": "Lembrar de Mim", "ar": "تذكرني", "ur": "مجھے یاد رکھیں"},
    {"screenName": "registerScreen", "labelKey": "or", "en": "OR", "es": "O", "pt": "OU", "ar": "أو", "ur": "یا"},
    
    # School Create Screen
    {"screenName": "schoolCreate", "labelKey": "businessName", "en": "School / Dojo Name", "es": "Nombre de la Escuela / Dojo", "pt": "Nome da Escola / Dojo", "ar": "اسم المدرسة / الدوجو", "ur": "اسکول / ڈوجو کا نام"},
    {"screenName": "schoolCreate", "labelKey": "businessNamePlaceholder", "en": "e.g. Cobra Martial Arts Academy", "es": "ej. Academia de Artes Marciales", "pt": "ex. Academia de Artes Marciais", "ar": "أكاديمية الفنون القتالية", "ur": "مثال: کوبرا مارشل آرٹس اکیڈمی"},
    {"screenName": "schoolCreate", "labelKey": "businessType", "en": "School Type", "es": "Tipo de Escuela", "pt": "Tipo de Escola", "ar": "نوع المدرسة", "ur": "اسکول کی قسم"},
    {"screenName": "schoolCreate", "labelKey": "businessTypePlaceholder", "en": "Select school category", "es": "Seleccione categoría", "pt": "Selecione categoria", "ar": "اختر الفئة", "ur": "کیٹیگری منتخب کریں"},
    {"screenName": "schoolCreate", "labelKey": "address", "en": "Full Address", "es": "Dirección Completa", "pt": "Endereço Completo", "ar": "العنوان الكامل", "ur": "مکمل پتہ"},
    {"screenName": "schoolCreate", "labelKey": "addressPlaceholder", "en": "Enter street address, city, state", "es": "Ingrese dirección completa", "pt": "Digite endereço completo", "ar": "أدخل العنوان", "ur": "گلی، شہر، ریاست درج کریں"},
    {"screenName": "schoolCreate", "labelKey": "businessPhoneNumber", "en": "Official Phone Number", "es": "Teléfono Oficial", "pt": "Telefone Oficial", "ar": "رقم هاتف المدرسة", "ur": "آفیشل فون نمبر"},
    {"screenName": "schoolCreate", "labelKey": "belts", "en": "Belt Grading System Offered?", "es": "¿Ofrece Sistema de Cinturones?", "pt": "Oferece Sistema de Faixas?", "ar": "هل تقدم نظام الأحزمة؟", "ur": "کیا بیلٹ گریڈنگ سسٹم موجود ہے؟"},
    {"screenName": "schoolCreate", "labelKey": "beltsPlaceholder", "en": "Select Belt Support", "es": "Seleccione", "pt": "Selecione", "ar": "اختر", "ur": "منتخب کریں"},
    {"screenName": "schoolCreate", "labelKey": "defaultLanguage", "en": "Primary Language", "es": "Idioma Principal", "pt": "Idioma Principal", "ar": "اللغة الأساسية", "ur": "بنیادی زبان"},
    {"screenName": "schoolCreate", "labelKey": "defaultCurrency", "en": "Billing Currency", "es": "Moneda de Cobro", "pt": "Moeda de Cobrança", "ar": "عملة الدفع", "ur": "کرنسی"},
    {"screenName": "schoolCreate", "labelKey": "activity", "en": "Martial Arts Disciplines Offered", "es": "Disciplinas de Artes Marciales", "pt": "Disciplinas Oferecidas", "ar": "الفنون القتالية المقدمة", "ur": "مارشل آرٹس کی اقسام"},
    {"screenName": "schoolCreate", "labelKey": "facilities", "en": "Available Dojo Facilities", "es": "Instalaciones Disponibles", "pt": "Instalações Disponíveis", "ar": "المرافق المتاحة", "ur": "دستیاب سہولیات"},
    {"screenName": "schoolCreate", "labelKey": "description", "en": "About the School / Mission", "es": "Descripción de la Escuela", "pt": "Descrição da Escola", "ar": "نبذة عن المدرسة", "ur": "اسکول کے بارے میں تفصیل"},
    {"screenName": "schoolCreate", "labelKey": "enterDescription", "en": "Describe your martial arts philosophy, trainers, and classes", "es": "Describa su academia", "pt": "Descreva sua academia", "ar": "اكتب وصف المدرسة", "ur": "اسکول کے بارے میں لکھیں"},
    {"screenName": "schoolCreate", "labelKey": "primaryButton", "en": "Save & Continue", "es": "Guardar y Continuar", "pt": "Salvar e Continuar", "ar": "حفظ ومتابعة", "ur": "محفوظ کریں اور آگے بڑھیں"},
]

async def seed_initial_data(db: AsyncSession):
    # Check if activities seeded
    act_check = await db.execute(select(Activity))
    if not act_check.scalars().first():
        for act in ACTIVITIES_DATA:
            db.add(Activity(
                id=act["id"],
                en=act["en"],
                es=act["es"],
                pt=act["pt"],
                ar=act["ar"],
                ur=act["ur"]
            ))
        await db.commit()
    
    # Check if facilities seeded
    fac_check = await db.execute(select(Facility))
    if not fac_check.scalars().first():
        for fac in FACILITIES_DATA:
            db.add(Facility(
                id=fac["id"],
                en=fac["en"],
                es=fac["es"],
                pt=fac["pt"],
                ar=fac["ar"],
                ur=fac["ur"]
            ))
        await db.commit()
        
    # Check if screen translations seeded
    tr_check = await db.execute(select(ScreenTranslationModel))
    if not tr_check.scalars().first():
        for tr in TRANSLATIONS_DATA:
            db.add(ScreenTranslationModel(
                screenName=tr["screenName"],
                labelKey=tr["labelKey"],
                en=tr["en"],
                es=tr["es"],
                pt=tr["pt"],
                ar=tr["ar"],
                ur=tr["ur"]
            ))
        await db.commit()
        
    # Seed default Demo Admin & School Owner user if none exists
    user_check = await db.execute(select(User).where(User.emailAddress == "admin@martialarts.com"))
    if not user_check.scalar_one_or_none():
        demo_user = User(
            firstName="Sensei",
            lastName="Master",
            userName="sensei_master",
            emailAddress="admin@martialarts.com",
            phoneNumber="+1234567890",
            passwordHash=get_password_hash("Password123!"),
            roleId=2,  # School Owner
            channel="Web",
            countryCode="+1",
            countryName="United States",
            address="100 Martial Way",
            city="Los Angeles",
            state="CA",
            country="United States"
        )
        db.add(demo_user)
        await db.commit()

    # Seed Default Martial Arts Classes
    from app.models.classes import ClassSession
    class_check = await db.execute(select(ClassSession))
    if not class_check.scalars().first():
        classes_data = [
            {
                "id": 101,
                "title": "Brazilian Jiu-Jitsu (BJJ) - Fundamentals",
                "discipline": "BJJ",
                "level": "All Levels",
                "instructor_name": "Master Rodrigo Silva (3rd Dan Black Belt)",
                "days_of_week": "Mon, Wed, Fri",
                "start_time": "07:00 AM",
                "end_time": "08:30 AM",
                "room_location": "Main Dojo - Mat A",
                "max_capacity": 20,
                "tag_color": "#3b82f6"
            },
            {
                "id": 102,
                "title": "Muay Thai & Striking Conditioning",
                "discipline": "MUAY_THAI",
                "level": "Intermediate / Advanced",
                "instructor_name": "Kru Somchai Thong",
                "days_of_week": "Tue, Thu, Sat",
                "start_time": "09:00 AM",
                "end_time": "10:30 AM",
                "room_location": "Heavy Bag Arena - Cage 1",
                "max_capacity": 15,
                "tag_color": "#ef4444"
            },
            {
                "id": 103,
                "title": "Shotokan Karate - Kata & Kumite",
                "discipline": "KARATE",
                "level": "White to Brown Belt",
                "instructor_name": "Sensei Takeshi Yamamoto",
                "days_of_week": "Mon, Wed, Fri",
                "start_time": "04:30 PM",
                "end_time": "06:00 PM",
                "room_location": "Traditional Tatami Hall",
                "max_capacity": 25,
                "tag_color": "#f59e0b"
            },
            {
                "id": 104,
                "title": "Olympic Taekwondo - High Kicks & Sparring",
                "discipline": "TAEKWONDO",
                "level": "All Belts",
                "instructor_name": "Master Jin-Woo Park",
                "days_of_week": "Tue, Thu",
                "start_time": "06:15 PM",
                "end_time": "07:45 PM",
                "room_location": "Agility Dojo - Mat B",
                "max_capacity": 20,
                "tag_color": "#10b981"
            },
            {
                "id": 105,
                "title": "Pro Boxing & Footwork Clinic",
                "discipline": "BOXING",
                "level": "All Levels",
                "instructor_name": "Coach Marcus Evans",
                "days_of_week": "Mon, Wed, Thu",
                "start_time": "08:00 PM",
                "end_time": "09:30 PM",
                "room_location": "Boxing Ring Zone",
                "max_capacity": 12,
                "tag_color": "#8b5cf6"
            }
        ]
        for c in classes_data:
            db.add(ClassSession(**c, is_active=True))
        await db.commit()

    # Seed Default Belt Progression
    from app.models.belts import StudentBeltHistory
    belt_check = await db.execute(select(StudentBeltHistory))
    if not belt_check.scalars().first():
        db.add(StudentBeltHistory(
            user_id=1,
            discipline="Brazilian Jiu-Jitsu",
            belt_rank="Blue Belt",
            stripes=2,
            awarded_by="Grandmaster Rodrigo Silva",
            certificate_no="CERT-BJJ-2026-904",
            notes="Excellent guard retention and technical sweeps."
        ))
        await db.commit()

