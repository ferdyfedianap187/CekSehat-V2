def validate_symptoms(symptoms):
    if len(symptoms) == 0:
        return False, "Belum ada gejala yang dikonfirmasi."

    if len(symptoms) < 3:
        return False, "Informasi gejala masih terbatas. Silakan berikan informasi tambahan."

    return True, "Informasi gejala dapat dilanjutkan ke tahap skrining."
