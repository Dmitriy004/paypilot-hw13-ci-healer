# Транспорт triage до нового виміру

До першого запиту ДЗ додаю OpenAI JSON mode (`response_format: json_object`) і журнал usage до розбору відповіді. Системні промпти, мапінг дій, правила захищених шляхів та фінансовий gate не змінюю. Це нова конфігурація виміру, не повтор лабораторного N=6.

Тест `test_json_mode_and_usage_survive_invalid_content`: RED — response_format відсутній. GREEN перевіряє формат запиту і наявність usage навіть для некоректного content. Usage-журнал не містить ключа або messages.

Довідка: https://developers.openai.com/api/docs/guides/structured-outputs#json-mode
