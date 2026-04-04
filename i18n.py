# backend/i18n.py

TRANSLATIONS = {
    'tr': {
        'error_auth_required': "Bu işlem için giriş yapmanız gerekmektedir.",
        'error_invalid_token': "Geçersiz veya süresi dolmuş anahtar. Lütfen tekrar giriş yapın.",
        'error_email_required': "E-posta ve şifre zorunludur.",
        'error_email_registered': "Bu e-posta adresi zaten kayıtlı.",
        'error_invalid_credentials': "Geçersiz e-posta veya şifre.",
        'error_user_not_found': "Kullanıcı bulunamadı.",
        'error_sync_id_required': "Senkronizasyon için kullanıcı ID'si gereklidir.",
        'success_sync': "Senkronizasyon başarılı.",
        'ai_recommendation_prompt': "Sen bir araç bütçe uzmanısın. Kullanıcının bütçesi: {budget} {currency}. Ona bu bütçeye uygun en iyi 3 araç seçeneğini, her birinin avantajlarını ve dezavantajlarını belirterek öner. Lütfen yanıtını {language} dilinde ver.",
        'ai_valuation_prompt': "Bu fotoğraftaki aracı analiz et. Markası, modeli ve yılı hakkında bilgi ver. Ayrıca, bu aracın şu anki yaklaşık piyasa değerini (tahmini olarak) söyle. Lütfen SADECE şu JSON formatında yanıt ver: {{\"brandAndModel\": \"...\", \"yearEstimate\": \"...\", \"minPrice\": \"...\", \"maxPrice\": \"...\"}}. Lütfen yanıtını {language} dilinde ver.",
        'error_no_file': "Dosya gönderilmedi.",
        'error_invalid_file': "Geçersiz dosya formatı. Lütfen bir görsel gönderin.",
    },
    'en': {
        'error_auth_required': "Authentication is required for this action.",
        'error_invalid_token': "Invalid or expired token. Please log in again.",
        'error_email_required': "Email and password are required.",
        'error_email_registered': "This email address is already registered.",
        'error_invalid_credentials': "Invalid email or password.",
        'error_user_not_found': "User not found.",
        'error_sync_id_required': "User ID is required for sync.",
        'success_sync': "Synchronization successful.",
        'ai_recommendation_prompt': "You are a car budget expert. The user's budget is: {budget} {currency}. Recommend the best 3 car options for this budget, specifying advantages and disadvantages for each. Please provide your response in {language}.",
        'ai_valuation_prompt': "Analyze the car in this photo. Provide information about its make, model, and year. Also, state its current approximate market value (estimated). Please respond ONLY in this JSON format: {{\"brandAndModel\": \"...\", \"yearEstimate\": \"...\", \"minPrice\": \"...\", \"maxPrice\": \"...\"}}. Please provide your response in {language}.",
        'error_no_file': "No file sent.",
        'error_invalid_file': "Invalid file format. Please send an image.",
    }
}

def get_message(key, lang_code='tr', **kwargs):
    # Default to 'tr' if language not supported
    lang = lang_code.split('-')[0].lower() # Handle 'tr-TR' style
    if lang not in TRANSLATIONS:
        lang = 'en'
    
    msg = TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)
    if kwargs:
        return msg.format(**kwargs)
    return msg
