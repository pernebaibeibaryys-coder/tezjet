# -*- coding: utf-8 -*-
import os
import random
import string
from datetime import datetime, timedelta
from functools import wraps
from collections import defaultdict

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config['SECRET_KEY'] = 'tezjet-dev-secret-key-2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'tezjet.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Қалалар мен олардың микрорайондары
CITY_DISTRICTS = {
    "Алматы": [
        {"name": "Алмалы", "address": "Төле би көш., 75"},
        {"name": "Әуезов", "address": "Райымбек даңғылы, 45"},
        {"name": "Бостандық", "address": "Әл-Фараби даңғылы, 25"},
        {"name": "Жетісу", "address": "Жібек жолы көш., 12"},
        {"name": "Медеу", "address": "Құнаев көш., 8"},
        {"name": "Наурызбай", "address": "Наурызбай көш., 15"},
        {"name": "Түрксіб", "address": "Сүйінбай даңғылы, 34"},
        {"name": "Алатау", "address": "Алатау көш., 56"},
        {"name": "Ақсай", "address": "Ақсай-1, 7 көше, 23"},
        {"name": "Көктем", "address": "Көктем-2, 12 көше, 45"},
        {"name": "Самал", "address": "Самал-1, 5 көше, 67"},
        {"name": "Орбита", "address": "Орбита-3, 15 көше, 89"},
        {"name": "Мамыр", "address": "Мамыр-5, 8 көше, 34"},
        {"name": "Шаңырақ", "address": "Шаңырақ-2, 45 көше, 12"},
        {"name": "Ақбұлақ", "address": "Ақбұлақ-3, 23 көше, 78"},
        {"name": "Қалқаман", "address": "Қалқаман-1, 34 көше, 56"},
        {"name": "Жаңақала", "address": "Жаңақала, 12 көше, 90"},
        {"name": "Керемет", "address": "Керемет-2, 67 көше, 23"},
        {"name": "Нұрлы", "address": "Нұрлы-1, 89 көше, 45"},
        {"name": "Асыл", "address": "Асыл-3, 56 көше, 78"},
        {"name": "Береке", "address": "Береке-4, 34 көше, 12"},
        {"name": "Достық", "address": "Достық даңғылы, 67"},
        {"name": "Тұран", "address": "Тұран көш., 23"},
        {"name": "Мәдениет", "address": "Мәдениет көш., 45"},
        {"name": "Жайлау", "address": "Жайлау көш., 56"}
    ],
    "Астана": [
        {"name": "Алматы", "address": "Алматы көш., 12"},
        {"name": "Сарыарқа", "address": "Сарыарқа даңғылы, 34"},
        {"name": "Есіл", "address": "Есіл көш., 56"},
        {"name": "Байқоңыр", "address": "Байқоңыр көш., 78"},
        {"name": "Нұра", "address": "Нұра көш., 90"},
        {"name": "Жастар", "address": "Жастар көш., 23"},
        {"name": "Көктал", "address": "Көктал-1, 45 көше, 67"},
        {"name": "Қошқарбаев", "address": "Қошқарбаев көш., 89"},
        {"name": "Ақбұлақ", "address": "Ақбұлақ-2, 12 көше, 34"},
        {"name": "Астана", "address": "Астана даңғылы, 56"},
        {"name": "Жұлдыз", "address": "Жұлдыз-1, 78 көше, 90"},
        {"name": "Күнту", "address": "Күнту-2, 23 көше, 45"},
        {"name": "Нұрлыжол", "address": "Нұрлыжол даңғылы, 67"},
        {"name": "Сарыбұлақ", "address": "Сарыбұлақ көш., 89"},
        {"name": "Тәуелсіздік", "address": "Тәуелсіздік даңғылы, 12"},
        {"name": "Ұлы дала", "address": "Ұлы дала көш., 34"},
        {"name": "Шаңырақ", "address": "Шаңырақ-3, 56 көше, 78"},
        {"name": "Ынтымақ", "address": "Ынтымақ көш., 90"},
        {"name": "Әділет", "address": "Әділет көш., 23"},
        {"name": "Болашақ", "address": "Болашақ даңғылы, 45"},
        {"name": "Дарабоз", "address": "Дарабоз көш., 67"},
        {"name": "Елорда", "address": "Елорда даңғылы, 89"},
        {"name": "Жайлау", "address": "Жайлау көш., 12"},
        {"name": "Зерде", "address": "Зерде-1, 34 көше, 56"},
        {"name": "Иман", "address": "Иман көш., 78"}
    ],
    "Шымкент": [
        {"name": "Әл-Фараби", "address": "Әл-Фараби даңғылы, 34"},
        {"name": "Еңбекші", "address": "Еңбекші көш., 56"},
        {"name": "Қаратау", "address": "Қаратау көш., 78"},
        {"name": "Тұран", "address": "Тұран көш., 90"},
        {"name": "Бадам", "address": "Бадам көш., 12"},
        {"name": "Жібек", "address": "Жібек көш., 23"},
        {"name": "Көктем", "address": "Көктем-1, 45 көше, 67"},
        {"name": "Нұр", "address": "Нұр даңғылы, 89"},
        {"name": "Самал", "address": "Самал көш., 12"},
        {"name": "Шығыс", "address": "Шығыс көш., 34"},
        {"name": "Ақтас", "address": "Ақтас көш., 56"},
        {"name": "Береке", "address": "Береке көш., 78"},
        {"name": "Гүлстан", "address": "Гүлстан көш., 90"},
        {"name": "Достық", "address": "Достық даңғылы, 12"},
        {"name": "Еркіндік", "address": "Еркіндік көш., 34"},
        {"name": "Жайлау", "address": "Жайлау көш., 56"},
        {"name": "Зерде", "address": "Зерде көш., 78"},
        {"name": "Игілік", "address": "Игілік көш., 90"},
        {"name": "Керуен", "address": "Керуен көш., 12"},
        {"name": "Лашын", "address": "Лашын көш., 34"},
        {"name": "Мерей", "address": "Мерей көш., 56"},
        {"name": "Нұрлы", "address": "Нұрлы көш., 78"},
        {"name": "Орда", "address": "Орда даңғылы, 90"},
        {"name": "Перзент", "address": "Перзент көш., 12"},
        {"name": "Руханият", "address": "Руханият көш., 34"}
    ],
    "Қарағанды": [
        {"name": "Қазыбек би", "address": "Қазыбек би көш., 45"},
        {"name": "Октябрь", "address": "Октябрь көш., 67"},
        {"name": "Майқұдық", "address": "Майқұдық көш., 89"},
        {"name": "Пришахтинск", "address": "Пришахтинск көш., 12"},
        {"name": "Сортировка", "address": "Сортировка көш., 34"},
        {"name": "Ақбұлақ", "address": "Ақбұлақ көш., 56"},
        {"name": "Береке", "address": "Береке көш., 78"},
        {"name": "Гагарин", "address": "Гагарин даңғылы, 90"},
        {"name": "Достық", "address": "Достық көш., 12"},
        {"name": "Ертіс", "address": "Ертіс көш., 34"},
        {"name": "Жайлау", "address": "Жайлау көш., 56"},
        {"name": "Зерде", "address": "Зерде көш., 78"},
        {"name": "Игілік", "address": "Игілік көш., 90"},
        {"name": "Көктем", "address": "Көктем көш., 12"},
        {"name": "Ленин", "address": "Ленин даңғылы, 34"},
        {"name": "Мұқанов", "address": "Мұқанов көш., 56"},
        {"name": "Нұрлы", "address": "Нұрлы көш., 78"},
        {"name": "Орбита", "address": "Орбита көш., 90"},
        {"name": "Первомай", "address": "Первомай көш., 12"},
        {"name": "Самал", "address": "Самал көш., 34"},
        {"name": "Тұран", "address": "Тұран көш., 56"},
        {"name": "Университет", "address": "Университет даңғылы, 78"},
        {"name": "Федоров", "address": "Федоров көш., 90"},
        {"name": "Шахтер", "address": "Шахтер даңғылы, 12"},
        {"name": "Ынтымақ", "address": "Ынтымақ көш., 34"}
    ],
    "Ақтөбе": [
        {"name": "Батыс", "address": "Батыс көш., 23"},
        {"name": "Шығыс", "address": "Шығыс көш., 45"},
        {"name": "Орталық", "address": "Орталық даңғылы, 67"},
        {"name": "Солтүстік", "address": "Солтүстік көш., 89"},
        {"name": "Оңтүстік", "address": "Оңтүстік көш., 12"},
        {"name": "Ақбұлақ", "address": "Ақбұлақ көш., 34"},
        {"name": "Береке", "address": "Береке көш., 56"},
        {"name": "Гүлстан", "address": "Гүлстан көш., 78"},
        {"name": "Достық", "address": "Достық даңғылы, 90"},
        {"name": "Еркіндік", "address": "Еркіндік көш., 12"},
        {"name": "Жайлау", "address": "Жайлау көш., 34"},
        {"name": "Зерде", "address": "Зерде көш., 56"},
        {"name": "Игілік", "address": "Игілік көш., 78"},
        {"name": "Көктем", "address": "Көктем көш., 90"},
        {"name": "Лашын", "address": "Лашын көш., 12"},
        {"name": "Мерей", "address": "Мерей көш., 34"},
        {"name": "Нұрлы", "address": "Нұрлы көш., 56"},
        {"name": "Орда", "address": "Орда даңғылы, 78"},
        {"name": "Перзент", "address": "Перзент көш., 90"},
        {"name": "Руханият", "address": "Руханият көш., 12"},
        {"name": "Самал", "address": "Самал көш., 34"},
        {"name": "Тұран", "address": "Тұран көш., 56"},
        {"name": "Ұлан", "address": "Ұлан көш., 78"},
        {"name": "Фараби", "address": "Фараби даңғылы, 90"},
        {"name": "Ынтымақ", "address": "Ынтымақ көш., 12"}
    ],
    "Тараз": [
        {"name": "Абай", "address": "Абай даңғылы, 34"},
        {"name": "Байзақ", "address": "Байзақ көш., 56"},
        {"name": "Жамбыл", "address": "Жамбыл даңғылы, 78"},
        {"name": "Қаратай", "address": "Қаратай көш., 90"},
        {"name": "Қызылжар", "address": "Қызылжар көш., 12"},
        {"name": "Ақбұлақ", "address": "Ақбұлақ көш., 34"},
        {"name": "Береке", "address": "Береке көш., 56"},
        {"name": "Гүлстан", "address": "Гүлстан көш., 78"},
        {"name": "Достық", "address": "Достық даңғылы, 90"},
        {"name": "Еркіндік", "address": "Еркіндік көш., 12"},
        {"name": "Жайлау", "address": "Жайлау көш., 34"},
        {"name": "Зерде", "address": "Зерде көш., 56"},
        {"name": "Игілік", "address": "Игілік көш., 78"},
        {"name": "Көктем", "address": "Көктем көш., 90"},
        {"name": "Лашын", "address": "Лашын көш., 12"},
        {"name": "Мерей", "address": "Мерей көш., 34"},
        {"name": "Нұрлы", "address": "Нұрлы көш., 56"},
        {"name": "Орда", "address": "Орда даңғылы, 78"},
        {"name": "Перзент", "address": "Перзент көш., 90"},
        {"name": "Руханият", "address": "Руханият көш., 12"},
        {"name": "Самал", "address": "Самал көш., 34"},
        {"name": "Тұран", "address": "Тұран көш., 56"},
        {"name": "Ұлан", "address": "Ұлан көш., 78"},
        {"name": "Фараби", "address": "Фараби даңғылы, 90"},
        {"name": "Ынтымақ", "address": "Ынтымақ көш., 12"}
    ],
    "Павлодар": [
        {"name": "Ақсу", "address": "Ақсу көш., 45"},
        {"name": "Батыс", "address": "Батыс көш., 67"},
        {"name": "Жетісу", "address": "Жетісу көш., 89"},
        {"name": "Қазақстан", "address": "Қазақстан даңғылы, 12"},
        {"name": "Май", "address": "Май көш., 34"},
        {"name": "Ақбұлақ", "address": "Ақбұлақ көш., 56"},
        {"name": "Береке", "address": "Береке көш., 78"},
        {"name": "Гүлстан", "address": "Гүлстан көш., 90"},
        {"name": "Достық", "address": "Достық даңғылы, 12"},
        {"name": "Еркіндік", "address": "Еркіндік көш., 34"},
        {"name": "Жайлау", "address": "Жайлау көш., 56"},
        {"name": "Зерде", "address": "Зерде көш., 78"},
        {"name": "Игілік", "address": "Игілік көш., 90"},
        {"name": "Көктем", "address": "Көктем көш., 12"},
        {"name": "Лашын", "address": "Лашын көш., 34"},
        {"name": "Мерей", "address": "Мерей көш., 56"},
        {"name": "Нұрлы", "address": "Нұрлы көш., 78"},
        {"name": "Орда", "address": "Орда даңғылы, 90"},
        {"name": "Перзент", "address": "Перзент көш., 12"},
        {"name": "Руханият", "address": "Руханият көш., 34"},
        {"name": "Самал", "address": "Самал көш., 56"},
        {"name": "Тұран", "address": "Тұран көш., 78"},
        {"name": "Ұлан", "address": "Ұлан көш., 90"},
        {"name": "Фараби", "address": "Фараби даңғылы, 12"},
        {"name": "Ынтымақ", "address": "Ынтымақ көш., 34"}
    ],
    "Өскемен": [
        {"name": "Алтай", "address": "Алтай көш., 56"},
        {"name": "Батыс", "address": "Батыс көш., 78"},
        {"name": "Жаңа", "address": "Жаңа көш., 90"},
        {"name": "Киров", "address": "Киров көш., 12"},
        {"name": "Металлург", "address": "Металлург даңғылы, 34"},
        {"name": "Ақбұлақ", "address": "Ақбұлақ көш., 56"},
        {"name": "Береке", "address": "Береке көш., 78"},
        {"name": "Гүлстан", "address": "Гүлстан көш., 90"},
        {"name": "Достық", "address": "Достық даңғылы, 12"},
        {"name": "Еркіндік", "address": "Еркіндік көш., 34"},
        {"name": "Жайлау", "address": "Жайлау көш., 56"},
        {"name": "Зерде", "address": "Зерде көш., 78"},
        {"name": "Игілік", "address": "Игілік көш., 90"},
        {"name": "Көктем", "address": "Көктем көш., 12"},
        {"name": "Лашын", "address": "Лашын көш., 34"},
        {"name": "Мерей", "address": "Мерей көш., 56"},
        {"name": "Нұрлы", "address": "Нұрлы көш., 78"},
        {"name": "Орда", "address": "Орда даңғылы, 90"},
        {"name": "Перзент", "address": "Перзент көш., 12"},
        {"name": "Руханият", "address": "Руханият көш., 34"},
        {"name": "Самал", "address": "Самал көш., 56"},
        {"name": "Тұран", "address": "Тұран көш., 78"},
        {"name": "Ұлан", "address": "Ұлан көш., 90"},
        {"name": "Фараби", "address": "Фараби даңғылы, 12"},
        {"name": "Ынтымақ", "address": "Ынтымақ көш., 34"}
    ],
    "Семей": [
        {"name": "Абай", "address": "Абай даңғылы, 67"},
        {"name": "Алаш", "address": "Алаш көш., 89"},
        {"name": "Достық", "address": "Достық даңғылы, 12"},
        {"name": "Ертіс", "address": "Ертіс көш., 34"},
        {"name": "Жаңа", "address": "Жаңа көш., 56"},
        {"name": "Ақбұлақ", "address": "Ақбұлақ көш., 78"},
        {"name": "Береке", "address": "Береке көш., 90"},
        {"name": "Гүлстан", "address": "Гүлстан көш., 12"},
        {"name": "Еркіндік", "address": "Еркіндік көш., 56"},
        {"name": "Жайлау", "address": "Жайлау көш., 78"},
        {"name": "Зерде", "address": "Зерде көш., 90"},
        {"name": "Игілік", "address": "Игілік көш., 12"},
        {"name": "Көктем", "address": "Көктем көш., 34"},
        {"name": "Лашын", "address": "Лашын көш., 56"},
        {"name": "Мерей", "address": "Мерей көш., 78"},
        {"name": "Нұрлы", "address": "Нұрлы көш., 90"},
        {"name": "Орда", "address": "Орда даңғылы, 12"},
        {"name": "Перзент", "address": "Перзент көш., 34"},
        {"name": "Руханият", "address": "Руханият көш., 56"},
        {"name": "Самал", "address": "Самал көш., 78"},
        {"name": "Тұран", "address": "Тұран көш., 90"},
        {"name": "Ұлан", "address": "Ұлан көш., 12"},
        {"name": "Фараби", "address": "Фараби даңғылы, 34"},
        {"name": "Ынтымақ", "address": "Ынтымақ көш., 56"}
    ],
    "Атырау": [
        {"name": "Авангард", "address": "Авангард көш., 23"},
        {"name": "Батыс", "address": "Батыс көш., 45"},
        {"name": "Жайық", "address": "Жайық көш., 67"},
        {"name": "Қазақстан", "address": "Қазақстан даңғылы, 89"},
        {"name": "Сарыарқа", "address": "Сарыарқа көш., 12"},
        {"name": "Ақбұлақ", "address": "Ақбұлақ көш., 34"},
        {"name": "Береке", "address": "Береке көш., 56"},
        {"name": "Гүлстан", "address": "Гүлстан көш., 78"},
        {"name": "Достық", "address": "Достық даңғылы, 90"},
        {"name": "Еркіндік", "address": "Еркіндік көш., 12"},
        {"name": "Жайлау", "address": "Жайлау көш., 34"},
        {"name": "Зерде", "address": "Зерде көш., 56"},
        {"name": "Игілік", "address": "Игілік көш., 78"},
        {"name": "Көктем", "address": "Көктем көш., 90"},
        {"name": "Лашын", "address": "Лашын көш., 12"},
        {"name": "Мерей", "address": "Мерей көш., 34"},
        {"name": "Нұрлы", "address": "Нұрлы көш., 56"},
        {"name": "Орда", "address": "Орда даңғылы, 78"},
        {"name": "Перзент", "address": "Перзент көш., 90"},
        {"name": "Руханият", "address": "Руханият көш., 12"},
        {"name": "Самал", "address": "Самал көш., 34"},
        {"name": "Тұран", "address": "Тұран көш., 56"},
        {"name": "Ұлан", "address": "Ұлан көш., 78"},
        {"name": "Фараби", "address": "Фараби даңғылы, 90"},
        {"name": "Ынтымақ", "address": "Ынтымақ көш., 12"}
    ],
    "Қостанай": [
        {"name": "Алаш", "address": "Алаш көш., 45"},
        {"name": "Батыс", "address": "Батыс көш., 67"},
        {"name": "Достық", "address": "Достық даңғылы, 89"},
        {"name": "Жаңа", "address": "Жаңа көш., 12"},
        {"name": "Қазақстан", "address": "Қазақстан даңғылы, 34"},
        {"name": "Ақбұлақ", "address": "Ақбұлақ көш., 56"},
        {"name": "Береке", "address": "Береке көш., 78"},
        {"name": "Гүлстан", "address": "Гүлстан көш., 90"},
        {"name": "Еркіндік", "address": "Еркіндік көш., 12"},
        {"name": "Жайлау", "address": "Жайлау көш., 34"},
        {"name": "Зерде", "address": "Зерде көш., 56"},
        {"name": "Игілік", "address": "Игілік көш., 78"},
        {"name": "Көктем", "address": "Көктем көш., 90"},
        {"name": "Лашын", "address": "Лашын көш., 12"},
        {"name": "Мерей", "address": "Мерей көш., 34"},
        {"name": "Нұрлы", "address": "Нұрлы көш., 56"},
        {"name": "Орда", "address": "Орда даңғылы, 78"},
        {"name": "Перзент", "address": "Перзент көш., 90"},
        {"name": "Руханият", "address": "Руханият көш., 12"},
        {"name": "Самал", "address": "Самал көш., 34"},
        {"name": "Тұран", "address": "Тұран көш., 56"},
        {"name": "Ұлан", "address": "Ұлан көш., 78"},
        {"name": "Фараби", "address": "Фараби даңғылы, 90"},
        {"name": "Ынтымақ", "address": "Ынтымақ көш., 12"}
    ],
    "Петропавл": [
        {"name": "Батыс", "address": "Батыс көш., 23"},
        {"name": "Жаңа", "address": "Жаңа көш., 45"},
        {"name": "Қазақстан", "address": "Қазақстан даңғылы, 67"},
        {"name": "Орталық", "address": "Орталық даңғылы, 89"},
        {"name": "Солтүстік", "address": "Солтүстік көш., 12"},
        {"name": "Ақбұлақ", "address": "Ақбұлақ көш., 34"},
        {"name": "Береке", "address": "Береке көш., 56"},
        {"name": "Гүлстан", "address": "Гүлстан көш., 78"},
        {"name": "Достық", "address": "Достық даңғылы, 90"},
        {"name": "Еркіндік", "address": "Еркіндік көш., 12"},
        {"name": "Жайлау", "address": "Жайлау көш., 34"},
        {"name": "Зерде", "address": "Зерде көш., 56"},
        {"name": "Игілік", "address": "Игілік көш., 78"},
        {"name": "Көктем", "address": "Көктем көш., 90"},
        {"name": "Лашын", "address": "Лашын көш., 12"},
        {"name": "Мерей", "address": "Мерей көш., 34"},
        {"name": "Нұрлы", "address": "Нұрлы көш., 56"},
        {"name": "Орда", "address": "Орда даңғылы, 78"},
        {"name": "Перзент", "address": "Перзент көш., 90"},
        {"name": "Руханият", "address": "Руханият көш., 12"},
        {"name": "Самал", "address": "Самал көш., 34"},
        {"name": "Тұран", "address": "Тұран көш., 56"},
        {"name": "Ұлан", "address": "Ұлан көш., 78"},
        {"name": "Фараби", "address": "Фараби даңғылы, 90"},
        {"name": "Ынтымақ", "address": "Ынтымақ көш., 12"}
    ],
    "Орал": [
        {"name": "Алаш", "address": "Алаш көш., 45"},
        {"name": "Батыс", "address": "Батыс көш., 67"},
        {"name": "Достық", "address": "Достық даңғылы, 89"},
        {"name": "Жайық", "address": "Жайық көш., 12"},
        {"name": "Қазақстан", "address": "Қазақстан даңғылы, 34"},
        {"name": "Ақбұлақ", "address": "Ақбұлақ көш., 56"},
        {"name": "Береке", "address": "Береке көш., 78"},
        {"name": "Гүлстан", "address": "Гүлстан көш., 90"},
        {"name": "Еркіндік", "address": "Еркіндік көш., 12"},
        {"name": "Жайлау", "address": "Жайлау көш., 34"},
        {"name": "Зерде", "address": "Зерде көш., 56"},
        {"name": "Игілік", "address": "Игілік көш., 78"},
        {"name": "Көктем", "address": "Көктем көш., 90"},
        {"name": "Лашын", "address": "Лашын көш., 12"},
        {"name": "Мерей", "address": "Мерей көш., 34"},
        {"name": "Нұрлы", "address": "Нұрлы көш., 56"},
        {"name": "Орда", "address": "Орда даңғылы, 78"},
        {"name": "Перзент", "address": "Перзент көш., 90"},
        {"name": "Руханият", "address": "Руханият көш., 12"},
        {"name": "Самал", "address": "Самал көш., 34"},
        {"name": "Тұран", "address": "Тұран көш., 56"},
        {"name": "Ұлан", "address": "Ұлан көш., 78"},
        {"name": "Фараби", "address": "Фараби даңғылы, 90"},
        {"name": "Ынтымақ", "address": "Ынтымақ көш., 12"}
    ],
    "Көкшетау": [
        {"name": "Абай", "address": "Абай даңғылы, 23"},
        {"name": "Батыс", "address": "Батыс көш., 45"},
        {"name": "Бурабай", "address": "Бурабай көш., 67"},
        {"name": "Достық", "address": "Достық даңғылы, 89"},
        {"name": "Қазақстан", "address": "Қазақстан даңғылы, 12"},
        {"name": "Ақбұлақ", "address": "Ақбұлақ көш., 34"},
        {"name": "Береке", "address": "Береке көш., 56"},
        {"name": "Гүлстан", "address": "Гүлстан көш., 78"},
        {"name": "Еркіндік", "address": "Еркіндік көш., 90"},
        {"name": "Жайлау", "address": "Жайлау көш., 12"},
        {"name": "Зерде", "address": "Зерде көш., 34"},
        {"name": "Игілік", "address": "Игілік көш., 56"},
        {"name": "Көктем", "address": "Көктем көш., 78"},
        {"name": "Лашын", "address": "Лашын көш., 90"},
        {"name": "Мерей", "address": "Мерей көш., 12"},
        {"name": "Нұрлы", "address": "Нұрлы көш., 34"},
        {"name": "Орда", "address": "Орда даңғылы, 56"},
        {"name": "Перзент", "address": "Перзент көш., 78"},
        {"name": "Руханият", "address": "Руханият көш., 90"},
        {"name": "Самал", "address": "Самал көш., 12"},
        {"name": "Тұран", "address": "Тұран көш., 34"},
        {"name": "Ұлан", "address": "Ұлан көш., 56"},
        {"name": "Фараби", "address": "Фараби даңғылы, 78"},
        {"name": "Ынтымақ", "address": "Ынтымақ көш., 90"}
    ],
    "Талдықорған": [
        {"name": "Алаш", "address": "Алаш көш., 34"},
        {"name": "Батыс", "address": "Батыс көш., 56"},
        {"name": "Достық", "address": "Достық даңғылы, 78"},
        {"name": "Жетісу", "address": "Жетісу көш., 90"},
        {"name": "Қазақстан", "address": "Қазақстан даңғылы, 12"},
        {"name": "Ақбұлақ", "address": "Ақбұлақ көш., 34"},
        {"name": "Береке", "address": "Береке көш., 56"},
        {"name": "Гүлстан", "address": "Гүлстан көш., 78"},
        {"name": "Еркіндік", "address": "Еркіндік көш., 90"},
        {"name": "Жайлау", "address": "Жайлау көш., 12"},
        {"name": "Зерде", "address": "Зерде көш., 34"},
        {"name": "Игілік", "address": "Игілік көш., 56"},
        {"name": "Көктем", "address": "Көктем көш., 78"},
        {"name": "Лашын", "address": "Лашын көш., 90"},
        {"name": "Мерей", "address": "Мерей көш., 12"},
        {"name": "Нұрлы", "address": "Нұрлы көш., 34"},
        {"name": "Орда", "address": "Орда даңғылы, 56"},
        {"name": "Перзент", "address": "Перзент көш., 78"},
        {"name": "Руханият", "address": "Руханият көш., 90"},
        {"name": "Самал", "address": "Самал көш., 12"},
        {"name": "Тұран", "address": "Тұран көш., 34"},
        {"name": "Ұлан", "address": "Ұлан көш., 56"},
        {"name": "Фараби", "address": "Фараби даңғылы, 78"},
        {"name": "Ынтымақ", "address": "Ынтымақ көш., 90"}
    ]
}

PACKAGE_TYPES = {
    "document": {"name": "Құжат", "base_price": 500, "per_kg": 0},
    "small": {"name": "Шағын посылка (дейін 2кг)", "base_price": 1200, "per_kg": 300},
    "medium": {"name": "Орташа посылка (2-10кг)", "base_price": 2000, "per_kg": 250},
    "large": {"name": "Үлкен посылка (10кг+)", "base_price": 3500, "per_kg": 200},
}


class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user')
    city = db.Column(db.String(100))
    address = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Branch(db.Model):
    __tablename__ = 'branches'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    district = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20))
    work_hours = db.Column(db.String(100), default="09:00 - 20:00")
    index = db.Column(db.String(10), unique=True, nullable=False)


class Parcel(db.Model):
    __tablename__ = 'parcels'
    id = db.Column(db.Integer, primary_key=True)
    tracking_number = db.Column(db.String(20), unique=True, nullable=False)
    pickup_code = db.Column(db.String(10), unique=True, nullable=False)

    sender_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    sender_name = db.Column(db.String(150), nullable=False)
    sender_phone = db.Column(db.String(20), nullable=False)
    sender_city = db.Column(db.String(100), nullable=False)
    sender_address = db.Column(db.String(255), nullable=False)
    sender_branch_index = db.Column(db.String(10), nullable=False)

    receiver_name = db.Column(db.String(150), nullable=False)
    receiver_phone = db.Column(db.String(20), nullable=False)
    receiver_city = db.Column(db.String(100), nullable=False)
    receiver_address = db.Column(db.String(255), nullable=False)
    receiver_branch_index = db.Column(db.String(10), nullable=False)

    package_type = db.Column(db.String(20), nullable=False)
    weight = db.Column(db.Float, default=1.0)
    description = db.Column(db.String(255))
    declared_value = db.Column(db.Float, default=0)

    price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), default="Қабылданды")
    payment_status = db.Column(db.String(20), default="Төленбеген")

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    estimated_delivery = db.Column(db.DateTime)
    delivered_at = db.Column(db.DateTime)


class TrackingHistory(db.Model):
    __tablename__ = 'tracking_history'
    id = db.Column(db.Integer, primary_key=True)
    parcel_id = db.Column(db.Integer, db.ForeignKey('parcels.id'), nullable=False)
    status = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(150))
    branch_index = db.Column(db.String(10))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    comment = db.Column(db.String(255))
    parcel = db.relationship('Parcel', backref=db.backref('history', order_by='TrackingHistory.timestamp'))


# Статустар тізбегі (Қазпошта стилінде)
TRACKING_STATUSES = [
    {"status": "Қабылданды", "icon": "📦", "desc": "Жөнелтілім бөлімшеге қабылданды"},
    {"status": "Сұрыптау орталығында", "icon": "🔄", "desc": "Посылка сұрыптау орталығына жеткізілді"},
    {"status": "Жолда", "icon": "🚚", "desc": "Посылка жеткізу жолында"},
    {"status": "Жеткізу бөлімшесінде", "icon": "🏢", "desc": "Посылка алушының қаласындағы бөлімшеге жетті"},
    {"status": "Жеткізушіде", "icon": "📬", "desc": "Посылка курьерге берілді"},
    {"status": "Жеткізілді", "icon": "✅", "desc": "Посылка алушыға жеткізілді"},
    {"status": "Қайтарылды", "icon": "↩️", "desc": "Посылка жіберушіге қайтарылды"}
]


def generate_tracking_number():
    while True:
        digits = ''.join(random.choices(string.digits, k=9))
        track = f"TJ{digits}KZ"
        if not Parcel.query.filter_by(tracking_number=track).first():
            return track


def generate_pickup_code():
    while True:
        code = ''.join(random.choices(string.digits, k=6))
        if not Parcel.query.filter_by(pickup_code=code).first():
            return code


def generate_branch_index(city, district):
    city_code = city[:2].upper()
    district_code = district[:3].upper()
    return f"{city_code}{district_code}{random.randint(100, 999)}"


def calculate_price(package_type, weight, sender_city, receiver_city):
    info = PACKAGE_TYPES.get(package_type, PACKAGE_TYPES['small'])
    price = info['base_price']
    if info['per_kg'] > 0 and weight > 1:
        price += (weight - 1) * info['per_kg']
    if sender_city != receiver_city:
        price += 500
    return round(price, 2)


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Жүйеге кіруіңіз қажет', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)

    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash('Рұқсат жоқ', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)

    return decorated


def create_initial_tracking(parcel_id, status, location, branch_index, comment):
    """Посылканың алғашқы трекинг жазбасын жасау"""
    history = TrackingHistory(
        parcel_id=parcel_id,
        status=status,
        location=location,
        branch_index=branch_index,
        comment=comment
    )
    db.session.add(history)
    db.session.commit()
    return history


@app.route('/')
def index():
    branch_count = Branch.query.count()
    parcel_count = Parcel.query.count()
    return render_template('index.html', branch_count=branch_count, parcel_count=parcel_count)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session['user_id'] = user.id
            session['user_name'] = user.full_name
            session['role'] = user.role
            flash(f'Қош келдіңіз, {user.full_name}!', 'success')
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('dashboard'))
        flash('Email немесе құпиясөз қате', 'danger')
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        city = request.form.get('city')
        address = request.form.get('address')
        password = request.form.get('password')
        password2 = request.form.get('password2')
        if password != password2:
            flash('Құпиясөздер сәйкес келмейді', 'danger')
            return redirect(url_for('register'))
        if User.query.filter_by(email=email).first():
            flash('Бұл email тіркелген', 'danger')
            return redirect(url_for('register'))
        if User.query.filter_by(phone=phone).first():
            flash('Бұл телефон нөмірі тіркелген', 'danger')
            return redirect(url_for('register'))
        user = User(full_name=full_name, email=email, phone=phone, city=city, address=address)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('Тіркелу сәтті өтті!', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', cities=list(CITY_DISTRICTS.keys()))


@app.route('/logout')
def logout():
    session.clear()
    flash('Сіз жүйеден шықтыңыз', 'info')
    return redirect(url_for('index'))


@app.route('/dashboard')
@login_required
def dashboard():
    user = User.query.get(session['user_id'])
    my_parcels = Parcel.query.filter_by(sender_id=user.id).order_by(Parcel.created_at.desc()).all()
    return render_template('dashboard.html', user=user, parcels=my_parcels)


@app.route('/track', methods=['GET', 'POST'])
def track():
    parcel = None
    history = []
    error = None
    tracking_number = request.args.get('tracking_number') or request.form.get('tracking_number')
    if tracking_number:
        parcel = Parcel.query.filter_by(tracking_number=tracking_number.strip().upper()).first()
        if parcel:
            history = TrackingHistory.query.filter_by(parcel_id=parcel.id).order_by(TrackingHistory.timestamp).all()
        else:
            error = "Бұндай трек-нөмірмен посылка табылмады"
    return render_template('track.html', parcel=parcel, history=history, error=error, tracking_number=tracking_number)


@app.route('/api/track/<tracking_number>')
def api_track(tracking_number):
    parcel = Parcel.query.filter_by(tracking_number=tracking_number.strip().upper()).first()
    if not parcel:
        return jsonify({"error": "Посылка табылмады"}), 404
    history = TrackingHistory.query.filter_by(parcel_id=parcel.id).order_by(TrackingHistory.timestamp).all()
    return jsonify({
        "parcel": {
            "tracking_number": parcel.tracking_number,
            "pickup_code": parcel.pickup_code,
            "status": parcel.status,
            "sender_city": parcel.sender_city,
            "receiver_city": parcel.receiver_city,
            "created_at": parcel.created_at.strftime("%d.%m.%Y %H:%M"),
            "estimated_delivery": parcel.estimated_delivery.strftime(
                "%d.%m.%Y %H:%M") if parcel.estimated_delivery else None,
            "delivered_at": parcel.delivered_at.strftime("%d.%m.%Y %H:%M") if parcel.delivered_at else None
        },
        "history": [
            {"status": h.status, "location": h.location, "branch_index": h.branch_index,
             "timestamp": h.timestamp.strftime("%d.%m.%Y %H:%M"), "comment": h.comment}
            for h in history
        ]
    })


@app.route('/tarifs')
def tarifs():
    return render_template('tarifs.html', package_types=PACKAGE_TYPES)


@app.route('/calculate', methods=['GET', 'POST'])
def calculate():
    result = None
    if request.method == 'POST':
        package_type = request.form.get('package_type')
        weight = float(request.form.get('weight', 1))
        sender_city = request.form.get('sender_city')
        receiver_city = request.form.get('receiver_city')
        price = calculate_price(package_type, weight, sender_city, receiver_city)
        days = 2 if sender_city == receiver_city else 3
        result = {'price': price, 'days': days}
    return render_template('calculate.html', cities=list(CITY_DISTRICTS.keys()), package_types=PACKAGE_TYPES,
                           result=result)


@app.route('/branches')
def branches():
    city_filter = request.args.get('city', '')
    district_filter = request.args.get('district', '')
    query = Branch.query
    if city_filter:
        query = query.filter_by(city=city_filter)
    if district_filter:
        query = query.filter_by(district=district_filter)
    all_branches = query.all()
    districts = [d['name'] for d in CITY_DISTRICTS.get(city_filter, [])] if city_filter else []
    return render_template('branches.html',
                           branches=all_branches,
                           cities=list(CITY_DISTRICTS.keys()),
                           districts=districts,
                           selected_city=city_filter,
                           selected_district=district_filter)


@app.route('/get_districts/<city>')
def get_districts(city):
    districts = [d['name'] for d in CITY_DISTRICTS.get(city, [])]
    return jsonify(districts)


# ==================== АДМИН ПАНЕЛЬ ====================

@app.route('/admin')
@admin_required
def admin_dashboard():
    total_parcels = Parcel.query.count()
    total_users = User.query.count()
    delivered = Parcel.query.filter_by(status="Жеткізілді").count()
    in_transit = Parcel.query.filter(Parcel.status.notin_(["Жеткізілді", "Қайтарылды"])).count()
    recent_parcels = Parcel.query.order_by(Parcel.created_at.desc()).limit(10).all()

    today = datetime.utcnow().date()
    today_parcels = Parcel.query.filter(db.func.date(Parcel.created_at) == today).count()

    city_stats = db.session.query(Parcel.sender_city, db.func.count(Parcel.id)).group_by(Parcel.sender_city).all()

    return render_template('admin/dashboard.html',
                           total_parcels=total_parcels,
                           total_users=total_users,
                           delivered=delivered,
                           in_transit=in_transit,
                           today_parcels=today_parcels,
                           city_stats=city_stats,
                           recent_parcels=recent_parcels)


@app.route('/admin/parcels')
@admin_required
def admin_parcels():
    status_filter = request.args.get('status', '')
    city_filter = request.args.get('city', '')
    search = request.args.get('search', '')

    query = Parcel.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    if city_filter:
        query = query.filter_by(sender_city=city_filter)
    if search:
        query = query.filter(
            db.or_(
                Parcel.tracking_number.contains(search),
                Parcel.sender_name.contains(search),
                Parcel.receiver_name.contains(search)
            )
        )

    parcels = query.order_by(Parcel.created_at.desc()).all()
    statuses = ["Қабылданды", "Сұрыптау орталығында", "Жолда", "Жеткізу бөлімшесінде", "Жеткізушіде", "Жеткізілді",
                "Қайтарылды"]
    cities = list(CITY_DISTRICTS.keys())

    return render_template('admin/parcels.html',
                           parcels=parcels,
                           statuses=statuses,
                           cities=cities,
                           status_filter=status_filter,
                           city_filter=city_filter,
                           search=search)


@app.route('/admin/users')
@admin_required
def admin_users():
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=users)


@app.route('/admin/branches', methods=['GET', 'POST'])
@admin_required
def admin_branches():
    if request.method == 'POST':
        city = request.form.get('city')
        district = request.form.get('district')
        index = generate_branch_index(city, district)
        branch = Branch(
            name=request.form.get('name'),
            city=city,
            district=district,
            address=request.form.get('address'),
            phone=request.form.get('phone'),
            work_hours=request.form.get('work_hours') or "09:00 - 20:00",
            index=index
        )
        db.session.add(branch)
        db.session.commit()
        flash(f'Бөлімше қосылды! Индекс: {index}', 'success')
        return redirect(url_for('admin_branches'))
    all_branches = Branch.query.all()
    return render_template('admin/branches.html',
                           branches=all_branches,
                           cities=list(CITY_DISTRICTS.keys()))


@app.route('/admin/branch/<int:branch_id>/delete', methods=['POST'])
@admin_required
def delete_branch(branch_id):
    branch = Branch.query.get_or_404(branch_id)
    db.session.delete(branch)
    db.session.commit()
    flash('Бөлімше жойылды', 'info')
    return redirect(url_for('admin_branches'))


@app.route('/admin/parcel/<int:parcel_id>', methods=['GET', 'POST'])
@admin_required
def admin_parcel_detail(parcel_id):
    parcel = Parcel.query.get_or_404(parcel_id)
    if request.method == 'POST':
        new_status = request.form.get('status')
        location = request.form.get('location')
        branch_index = request.form.get('branch_index')
        comment = request.form.get('comment')

        # Статусты жаңарту
        parcel.status = new_status
        if new_status == "Жеткізілді":
            parcel.delivered_at = datetime.utcnow()

        # Трекинг тарихына қосу
        history = TrackingHistory(
            parcel_id=parcel.id,
            status=new_status,
            location=location,
            branch_index=branch_index,
            comment=comment or f"Посылка статусы '{new_status}' жаңартылды"
        )
        db.session.add(history)
        db.session.commit()

        flash('Статус жаңартылды', 'success')
        return redirect(url_for('admin_parcel_detail', parcel_id=parcel.id))

    history = TrackingHistory.query.filter_by(parcel_id=parcel.id).order_by(TrackingHistory.timestamp).all()
    statuses = ["Қабылданды", "Сұрыптау орталығында", "Жолда", "Жеткізу бөлімшесінде", "Жеткізушіде", "Жеткізілді",
                "Қайтарылды"]
    branches = Branch.query.all()
    return render_template('admin/parcel_detail.html',
                           parcel=parcel,
                           history=history,
                           statuses=statuses,
                           branches=branches,
                           tracking_statuses=TRACKING_STATUSES)


@app.route('/admin/reports')
@admin_required
def admin_reports():
    total_parcels = Parcel.query.count()

    status_stats = db.session.query(Parcel.status, db.func.count(Parcel.id)).group_by(Parcel.status).all()

    from sqlalchemy import func
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    daily_stats = db.session.query(
        func.date(Parcel.created_at).label('date'),
        func.count(Parcel.id).label('count')
    ).filter(Parcel.created_at >= thirty_days_ago).group_by(func.date(Parcel.created_at)).order_by(
        func.date(Parcel.created_at)).all()

    city_stats = db.session.query(
        Parcel.sender_city,
        func.count(Parcel.id).label('total'),
        func.sum(Parcel.price).label('total_price')
    ).group_by(Parcel.sender_city).all()

    user_stats = db.session.query(
        User.full_name,
        func.count(Parcel.id).label('parcel_count'),
        func.sum(Parcel.price).label('total_spent')
    ).join(Parcel, User.id == Parcel.sender_id, isouter=True).group_by(User.id).order_by(
        func.count(Parcel.id).desc()).limit(10).all()

    delivered_parcels = Parcel.query.filter(Parcel.delivered_at.isnot(None)).all()
    avg_delivery_time = 0
    if delivered_parcels:
        total_hours = sum((p.delivered_at - p.created_at).total_seconds() / 3600 for p in delivered_parcels)
        avg_delivery_time = round(total_hours / len(delivered_parcels), 1)

    return render_template('admin/reports.html',
                           total_parcels=total_parcels,
                           status_stats=status_stats,
                           daily_stats=daily_stats,
                           city_stats=city_stats,
                           user_stats=user_stats,
                           avg_delivery_time=avg_delivery_time)


@app.route('/new_parcel', methods=['GET', 'POST'])
@login_required
def new_parcel():
    user_id = session.get('user_id')
    if not user_id:
        flash('Сессия мерзімі аяқталды. Қайта кіріңіз.', 'danger')
        return redirect(url_for('login'))

    user = User.query.get(user_id)
    if not user:
        flash('Пайдаланушы табылмады. Қайта тіркеліңіз.', 'danger')
        session.clear()
        return redirect(url_for('login'))

    if request.method == 'POST':
        try:
            tracking = generate_tracking_number()
            pickup_code = generate_pickup_code()

            sender_city = request.form.get('sender_city')
            receiver_city = request.form.get('receiver_city')
            sender_branch_index = request.form.get('sender_branch_index')
            receiver_branch_index = request.form.get('receiver_branch_index')

            if not sender_branch_index or not receiver_branch_index:
                flash('Жіберуші және алушы бөлімшелерін таңдаңыз!', 'danger')
                return redirect(url_for('new_parcel'))

            package_type = request.form.get('package_type')
            weight = float(request.form.get('weight', 1))
            price = calculate_price(package_type, weight, sender_city, receiver_city)
            days = 2 if sender_city == receiver_city else 3

            # Посылканы сақтау
            parcel = Parcel(
                tracking_number=tracking,
                pickup_code=pickup_code,
                sender_id=user.id,
                sender_name=request.form.get('sender_name'),
                sender_phone=request.form.get('sender_phone'),
                sender_city=sender_city,
                sender_address=request.form.get('sender_address'),
                sender_branch_index=sender_branch_index,
                receiver_name=request.form.get('receiver_name'),
                receiver_phone=request.form.get('receiver_phone'),
                receiver_city=receiver_city,
                receiver_address=request.form.get('receiver_address'),
                receiver_branch_index=receiver_branch_index,
                package_type=package_type,
                weight=weight,
                description=request.form.get('description'),
                declared_value=float(request.form.get('declared_value', 0) or 0),
                price=price,
                status="Қабылданды",
                estimated_delivery=datetime.utcnow() + timedelta(days=days)
            )
            db.session.add(parcel)
            db.session.commit()

            # 1-ші статус: Қабылданды
            sender_branch = Branch.query.filter_by(index=sender_branch_index).first()
            history1 = TrackingHistory(
                parcel_id=parcel.id,
                status="Қабылданды",
                location=sender_branch.name if sender_branch else sender_city,
                branch_index=sender_branch_index,
                comment=f"Посылка {sender_branch_index} бөлімшесіне қабылданды"
            )
            db.session.add(history1)
            db.session.commit()

            # 2-ші статус: Сұрыптау орталығында (15 минуттан кейін)
            if days > 1:
                history2 = TrackingHistory(
                    parcel_id=parcel.id,
                    status="Сұрыптау орталығында",
                    location=f"{sender_city} қаласы, Сұрыптау орталығы",
                    branch_index=None,
                    comment="Посылка сұрыптау орталығына жеткізілді"
                )
                db.session.add(history2)
                db.session.commit()

            # 3-ші статус: Жолда (1 сағаттан кейін)
            if days > 1:
                history3 = TrackingHistory(
                    parcel_id=parcel.id,
                    status="Жолда",
                    location=f"{sender_city} → {receiver_city}",
                    branch_index=None,
                    comment=f"Посылка {receiver_city} қаласына жолға шықты"
                )
                db.session.add(history3)
                db.session.commit()

            # 4-ші статус: Жеткізу бөлімшесінде (егер қалааралық болса)
            if days > 1:
                receiver_branch = Branch.query.filter_by(index=receiver_branch_index).first()
                history4 = TrackingHistory(
                    parcel_id=parcel.id,
                    status="Жеткізу бөлімшесінде",
                    location=receiver_branch.name if receiver_branch else receiver_city,
                    branch_index=receiver_branch_index,
                    comment=f"Посылка {receiver_branch_index} бөлімшесіне жеткізілді"
                )
                db.session.add(history4)
                db.session.commit()

            flash(f'Посылка тіркелді! Трек-нөмір: {tracking}, Қабылдау коды: {pickup_code}', 'success')
            return redirect(url_for('track', tracking_number=tracking))

        except Exception as e:
            db.session.rollback()
            flash(f'Қате орын алды: {str(e)}', 'danger')
            return redirect(url_for('new_parcel'))

    cities = list(CITY_DISTRICTS.keys())
    branches = Branch.query.all()
    return render_template('new_parcel.html',
                           user=user,
                           cities=cities,
                           package_types=PACKAGE_TYPES,
                           branches=branches)


@app.route('/get_branches/<city>')
def get_branches(city):
    branches = Branch.query.filter_by(city=city).all()
    return jsonify([{"id": b.id, "name": b.name, "index": b.index, "address": b.address} for b in branches])


@app.route('/pickup/<code>')
def pickup_by_code(code):
    parcel = Parcel.query.filter_by(pickup_code=code).first()
    if parcel:
        return redirect(url_for('track', tracking_number=parcel.tracking_number))
    flash('Қабылдау коды қате!', 'danger')
    return redirect(url_for('track'))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        if not User.query.filter_by(role='admin').first():
            admin = User(full_name="Әкімші", email="admin@tezjet.kz", phone="+77000000000", role="admin", city="Алматы",
                         address="Бас офис")
            admin.set_password("admin123")
            db.session.add(admin)
            db.session.commit()
            print("✓ Админ аккаунт жасалды: admin@tezjet.kz / admin123")

        if Branch.query.count() == 0:
            for city, districts in CITY_DISTRICTS.items():
                for district in districts:
                    index = generate_branch_index(city, district['name'])
                    branch = Branch(
                        name=f"TezJet {city} {district['name']}",
                        city=city,
                        district=district['name'],
                        address=district['address'],
                        phone=f"+7 700 {random.randint(100, 999)} {random.randint(10, 99)} {random.randint(10, 99)}",
                        work_hours="09:00 - 20:00",
                        index=index
                    )
                    db.session.add(branch)
            db.session.commit()
            print(f"✓ {Branch.query.count()} бөлімше қосылды")

        print("✓ Дерекқор дайын!")

    # Render үшін портты өзгерту
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)