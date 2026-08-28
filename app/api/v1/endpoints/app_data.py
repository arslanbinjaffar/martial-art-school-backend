from fastapi import APIRouter, Depends, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional
import time

from app.core.database import get_db
from app.core.response import success_response
from app.models.app_data import Activity, Facility
from app.schemas.app_data import GetAppDataRequest

router = APIRouter()

DEFAULT_LANGUAGES = [
    {"id": "en", "en": "English", "es": "Inglés", "pt": "Inglês", "ar": "الإنجليزية", "ur": "انگریزی"},
    {"id": "es", "en": "Spanish (Español)", "es": "Español", "pt": "Espanhol", "ar": "الإسبانية", "ur": "ہسپانوی"},
    {"id": "pt", "en": "Portuguese", "es": "Portugués", "pt": "Português", "ar": "البرتغالية", "ur": "پرتگالی"},
    {"id": "ar", "en": "Arabic (العربية)", "es": "Árabe", "pt": "Árabe", "ar": "العربية", "ur": "عربی"},
    {"id": "ur", "en": "Urdu (اردو)", "es": "Urdu", "pt": "Urdu", "ar": "الأردية", "ur": "اردو"},
]

DEFAULT_CURRENCIES = [
    {"id": "USD", "en": "USD ($)", "es": "USD ($)", "pt": "USD ($)", "ar": "دولار أمريكي ($)", "ur": "امریکی ڈالر ($)"},
    {"id": "EUR", "en": "EUR (€)", "es": "EUR (€)", "pt": "EUR (€)", "ar": "يورو (€)", "ur": "یورو (€)"},
    {"id": "GBP", "en": "GBP (£)", "es": "GBP (£)", "pt": "GBP (£)", "ar": "جنيه إسترليني (£)", "ur": "برطانوی پاؤنڈ (£)"},
    {"id": "CAD", "en": "CAD ($)", "es": "CAD ($)", "pt": "CAD ($)", "ar": "دولار كندي ($)", "ur": "کینیڈین ڈالر ($)"},
    {"id": "AUD", "en": "AUD ($)", "es": "AUD ($)", "pt": "AUD ($)", "ar": "دولار أسترالي ($)", "ur": "آسٹریلین ڈالر ($)"},
    {"id": "PKR", "en": "PKR (Rs)", "es": "PKR (Rs)", "pt": "PKR (Rs)", "ar": "روبية باكستانية (Rs)", "ur": "پاکستانی روپیہ (Rs)"},
]

DEFAULT_BUSINESS_TYPES = [
    {"id": "1", "en": "Martial Arts Academy / Dojo", "es": "Academia de Artes Marciales", "pt": "Academia de Artes Marciais", "ar": "أكاديمية فنون قتالية", "ur": "مارشل آرٹس اکیڈمی"},
    {"id": "2", "en": "Combat Sports & Boxing Club", "es": "Club de Deportes de Combate", "pt": "Clube de Luta e Boxe", "ar": "نادي الملاكمة والقتال", "ur": "باکسنگ اور کامبیٹ کلب"},
    {"id": "3", "en": "Self Defense & Fitness Training", "es": "Defensa Personal y Fitness", "pt": "Defesa Pessoal e Fitness", "ar": "الدفاع عن النفس واللياقة", "ur": "سیلف ڈیفنس اور فٹنس سینٹر"},
    {"id": "4", "en": "Youth & Kids Martial Arts Center", "es": "Centro Infantil de Artes Marciales", "pt": "Centro Infantil de Artes Marciais", "ar": "مركز الفنون القتالية للأطفال", "ur": "بچوں کا مارشل آرٹس سینٹر"},
]

VALIDATIONS_LIST = [
    {
        "key": "USER_FIRSTNAME",
        "pattern": "^[a-zA-Z\\s]{2,50}$",
        "notBlankMsgEn": "First name is required",
        "notBlankMsgEs": "El nombre es obligatorio",
        "notBlankMsgPt": "O primeiro nome é obrigatório",
        "notBlankMsgAr": "الاسم الأول مطلوب",
        "notBlankMsgUr": "پہلا نام درکار ہے",
        "patternMsgEn": "First name must contain 2-50 alphabetic characters",
        "patternMsgEs": "El nombre debe contener 2-50 letras",
        "patternMsgPt": "O nome deve conter 2-50 letras",
        "patternMsgAr": "يجب أن يحتوي الاسم على 2-50 حرفاً",
        "patternMsgUr": "پہلے نام میں 2 سے 50 حروف ہونے چاہئیں"
    },
    {
        "key": "USER_LASTNAME",
        "pattern": "^[a-zA-Z\\s]{2,50}$",
        "notBlankMsgEn": "Last name is required",
        "notBlankMsgEs": "El apellido es obligatorio",
        "notBlankMsgPt": "O sobrenome é obrigatório",
        "notBlankMsgAr": "اسم العائلة مطلوب",
        "notBlankMsgUr": "آخری نام درکار ہے",
        "patternMsgEn": "Last name must contain 2-50 alphabetic characters",
        "patternMsgEs": "El apellido debe contener 2-50 letras",
        "patternMsgPt": "O sobrenome deve conter 2-50 letras",
        "patternMsgAr": "يجب أن يحتوي اسم العائلة على 2-50 حرفاً",
        "patternMsgUr": "آخری نام میں 2 سے 50 حروف ہونے چاہئیں"
    },
    {
        "key": "EMAIL_ADDRESS",
        "pattern": "^[\\w-\\.]+@([\\w-]+\\.)+[\\w-]{2,4}$",
        "notBlankMsgEn": "Email is required",
        "notBlankMsgEs": "El correo es obligatorio",
        "notBlankMsgPt": "O email é obrigatório",
        "notBlankMsgAr": "البريد الإلكتروني مطلوب",
        "notBlankMsgUr": "ای میل درکار ہے",
        "patternMsgEn": "Invalid email address format",
        "patternMsgEs": "Formato de correo no válido",
        "patternMsgPt": "Formato de email inválido",
        "patternMsgAr": "صيغة البريد الإلكتروني غير صحيحة",
        "patternMsgUr": "ای میل کی درست فارمیٹ درج کریں"
    },
    {
        "key": "PHONE_NUMBER",
        "pattern": "^\\+?[1-9]\\d{1,14}$",
        "notBlankMsgEn": "Phone number is required",
        "notBlankMsgEs": "El número de teléfono es obligatorio",
        "notBlankMsgPt": "O número de telefone é obrigatório",
        "notBlankMsgAr": "رقم الهاتف مطلوب",
        "notBlankMsgUr": "فون نمبر درکار ہے",
        "patternMsgEn": "Please enter a valid phone number",
        "patternMsgEs": "Ingrese un número válido",
        "patternMsgPt": "Digite um número válido",
        "patternMsgAr": "الرجاء إدخال رقم هاتف صحيح",
        "patternMsgUr": "درست فون نمبر درج کریں"
    },
    {
        "key": "PASSWORD",
        "pattern": "^(?=.*[A-Za-z])(?=.*\\d)[A-Za-z\\d@$!%*#?&]{6,}$",
        "notBlankMsgEn": "Password is required",
        "notBlankMsgEs": "La contraseña es obligatoria",
        "notBlankMsgPt": "A senha é obrigatória",
        "notBlankMsgAr": "كلمة المرور مطلوبة",
        "notBlankMsgUr": "پاس ورڈ درکار ہے",
        "patternMsgEn": "Password must be at least 6 characters with letters and numbers",
        "patternMsgEs": "La contraseña debe tener al menos 6 caracteres",
        "patternMsgPt": "A senha deve ter pelo menos 6 caracteres",
        "patternMsgAr": "يجب أن تتكون كلمة المرور من 6 أحرف على الأقل",
        "patternMsgUr": "پاس ورڈ کم از کم 6 حروف پر مشتمل ہونا چاہیے"
    },
    {
        "key": "BUSINESS_NAME",
        "pattern": "^.{3,100}$",
        "notBlankMsgEn": "School name is required",
        "notBlankMsgEs": "El nombre es obligatorio",
        "notBlankMsgPt": "O nome é obrigatório",
        "notBlankMsgAr": "اسم المدرسة مطلوب",
        "notBlankMsgUr": "اسکول کا نام درکار ہے",
        "patternMsgEn": "School name must be between 3 and 100 characters",
        "patternMsgEs": "El nombre debe tener entre 3 y 100 caracteres",
        "patternMsgPt": "O nome deve ter entre 3 e 100 caracteres",
        "patternMsgAr": "يجب أن يتراوح اسم المدرسة بين 3 و 100 حرف",
        "patternMsgUr": "اسکول کا نام 3 سے 100 حروف کے درمیان ہونا چاہیے"
    },
    {
        "key": "ADDRESS",
        "pattern": "^.{5,255}$",
        "notBlankMsgEn": "Address is required",
        "notBlankMsgEs": "La dirección es obligatoria",
        "notBlankMsgPt": "O endereço é obrigatório",
        "notBlankMsgAr": "العنوان مطلوب",
        "notBlankMsgUr": "پتہ درکار ہے",
        "patternMsgEn": "Please enter a valid complete address",
        "patternMsgEs": "Ingrese una dirección válida",
        "patternMsgPt": "Digite um endereço válido",
        "patternMsgAr": "الرجاء إدخال عنوان صحيح",
        "patternMsgUr": "درست پتہ درج کریں"
    }
]

@router.post("/getAppData")
@router.get("/getAppData")
@router.post("/api/getAppData")
@router.get("/api/getAppData")
async def get_app_data(payload: Optional[GetAppDataRequest] = Body(None), db: AsyncSession = Depends(get_db)):
    start_time = time.time()
    
    # Query activities
    act_res = await db.execute(select(Activity))
    activities_db = act_res.scalars().all()
    activities_list = [
        {"id": str(a.id), "en": a.en, "es": a.es, "pt": a.pt, "ar": a.ar, "ur": a.ur}
        for a in activities_db
    ]
    
    # Query facilities
    fac_res = await db.execute(select(Facility))
    facilities_db = fac_res.scalars().all()
    facilities_list = [
        {"id": str(f.id), "en": f.en, "es": f.es, "pt": f.pt, "ar": f.ar, "ur": f.ur}
        for f in facilities_db
    ]
    
    app_data_payload = {
        "appTheme": {
            "title": "#1B2559",
            "subtitle": "#A3AED0",
            "detail": "#2B3674",
            "lightBorder": "#E0E5F2",
            "darkBorder": "#2B3674",
            "background": "#F4F7FE",
            "primaryColor": "#4318FF",
            "secondaryColor": "#6AD2FF",
            "primaryButton": "#4318FF",
            "secondaryButton": "#868CFF",
            "cancelButton": "#FF5B5B",
            "bookingButton": "#01B574",
            "cancelStatus": "#EE5D50",
            "activeStatus": "#01B574",
            "pendingStatus": "#FFB547"
        },
        "serverTimeZone": "UTC",
        "countryName": {
            "responseCode": 200,
            "responseMessage": "Success",
            "execTime": 5,
            "errors": None,
            "results": {
                "id": 1,
                "name": "United States",
                "countryFlagURL": "https://flagcdn.com/w40/us.png",
                "currency": "USD",
                "currencySymbol": "$",
                "currencySymbolBase64": "JA==",
                "countryCode": "+1",
                "phoneNumberLength": 10,
                "examplePhoneNumber": "5551234567",
                "status": True,
                "iso2": "US"
            }
        },
        "validations": VALIDATIONS_LIST,
        "statusData": {
            "activities": activities_list,
            "facilities": facilities_list,
            "language": DEFAULT_LANGUAGES,
            "currency": DEFAULT_CURRENCIES,
            "businessTypes": DEFAULT_BUSINESS_TYPES
        }
    }
    
    exec_time = int((time.time() - start_time) * 1000)
    return success_response(results=app_data_payload, message="App data loaded", exec_time=exec_time)
