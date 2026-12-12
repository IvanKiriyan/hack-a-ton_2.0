# Predictive Network Degradation & Root Cause

## Источники

Источник данных: [Shanghai Telecom Dataset](https://wangshangguang.github.io/telecom_dataset/).

Прямая ссылка на [Google-диск](https://drive.google.com/file/d/1TWD3QDBrsn90zxbDom94BF4fR-NOp0Pi/view?usp=sharing).

## Этапы конвертация данных

1. Выгружаем исходные данные (XLSX) в папку `data/raw`
2. Запускаем скрипт командой `python prepare_data.py`
3. Enjoy.  

![img1](/data/images/1_use_prepare_data.png)

## Работа с готовым датасетом

На выходе получаем `sessions_raw.parquet`, с которым можно работать: 
- исследовать
- очищать (в т.ч. от дублей и т.д.)
- моделировать

Итоговый путь к файлу:
`data/sessions_raw.parquet`

