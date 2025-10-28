#!/usr/bin/env python3
"""
Анализатор JSON логов чатов для извлечения информации об AI-driven development
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Any
from collections import defaultdict

class ChatLogAnalyzer:
    def __init__(self):
        # Расширенные категории ключевых слов для более точной классификации
        self.categories = {
            'MCP': [
                'mcp', 'model context protocol', 'mcp-server', 'mcp-client',
                'context protocol', 'mcp-1c', 'mcp-bsl', 'контекстный протокол'
            ],
            'Промпты': [
                'промпт', 'prompt', 'инструкция', 'instruction', 'system prompt',
                'user prompt', 'промптинг', 'prompting', 'rules', 'правила',
                'шаблон промпта', 'prompt template', 'chain of thought', 'cot'
            ],
            'IDE': [
                'ide', 'cursor', 'vscode', 'visual studio code', 'edt',
                'конфигуратор', 'среда разработки', 'редактор кода',
                'intellij', 'pycharm', 'webstorm', 'sublime', 'atom',
                'vim', 'emacs', 'notepad++', 'code editor'
            ],
            'LLM Модели': [
                'gpt', 'claude', 'deepseek', 'llm', 'модель', 'model',
                'chatgpt', 'gpt-4', 'gpt-3.5', 'claude-3', 'claude-2',
                'anthropic', 'openai', 'большая языковая модель',
                'language model', 'нейросеть', 'neural network',
                'трансформер', 'transformer', 'llama', 'mistral', 'gemini'
            ],
            '1С Разработка': [
                '1с', 'bsl', 'конфигуратор', 'edt', 'onescript', 'oscript',
                'платформа 1с', '1c platform', 'конфигурация', 'configuration',
                'модуль', 'процедура', 'функция', 'запрос', 'query',
                'справочник', 'документ', 'регистр', 'отчет', 'обработка'
            ],
            'Локальные LLM': [
                'локальн', 'local', 'onpremise', 'on-premise', 'offline',
                'самохост', 'self-hosted', 'приватн', 'private',
                'локальная модель', 'local model', 'ollama', 'lm studio',
                'gpu', 'видеокарта', 'vram', 'квантизация', 'quantization'
            ],
            'Вайб-кодинг': [
                'вайб-кодинг', 'вайбкодинг', 'vibe coding', 'ai-driven development',
                'ии-разработка', 'кодинг с ии', 'coding with ai',
                'ассистированная разработка', 'assisted development'
            ],
            'Инструменты': [
                'github', 'git', 'npm', 'pip', 'docker', 'kubernetes',
                'python', 'javascript', 'typescript', 'java', 'c#',
                'инструмент', 'tool', 'библиотека', 'library',
                'фреймворк', 'framework', 'api', 'sdk'
            ],
            'Аппаратное обеспечение': [
                'gpu', 'cpu', 'ram', 'vram', 'видеокарта', 'процессор',
                'память', 'железо', 'hardware', 'nvidia', 'amd',
                'rtx', 'gtx', 'radeon', 'cuda', 'opencl'
            ]
        }
        
        # Объединяем все ключевые слова для общего поиска AI-контента
        self.ai_keywords = []
        for category_keywords in self.categories.values():
            self.ai_keywords.extend(category_keywords)
        
        # Добавляем общие AI термины
        self.ai_keywords.extend([
            'ИИ', 'AI', 'искусственный интеллект', 'artificial intelligence',
            'машинное обучение', 'machine learning', 'ml', 'dl',
            'deep learning', 'глубокое обучение', 'токен', 'token',
            'контекст', 'context', 'генерация', 'generation',
            'кодогенерация', 'code generation', 'автокомплит', 'autocomplete'
        ])
        
        self.messages = []
        self.statistics = defaultdict(int)
        self.extracted_tips = []
        self.extracted_tools = []
        self.extracted_links = []
        self.content_filters = self.create_content_filters()
        
    def load_json_file(self, file_path: str) -> Dict[str, Any]:
        """Загрузка JSON файла с логами"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Ошибка при загрузке {file_path}: {e}")
            return {}
    
    def extract_text_from_message(self, message: Dict[str, Any]) -> str:
        """Извлечение текста из сообщения с обработкой различных типов"""
        text = ""
        
        # Простой текст
        if isinstance(message.get('text'), str):
            text = message['text']
        
        # Составной текст (массив объектов)
        elif isinstance(message.get('text'), list):
            for item in message['text']:
                if isinstance(item, str):
                    text += item
                elif isinstance(item, dict):
                    if 'text' in item:
                        text += item['text']
                    # Обработка специальных типов (ссылки, упоминания, хештеги)
                    elif item.get('type') == 'link':
                        text += item.get('text', '')
                    elif item.get('type') == 'mention':
                        text += item.get('text', '')
                    elif item.get('type') == 'hashtag':
                        text += item.get('text', '')
                    elif item.get('type') == 'code':
                        text += item.get('text', '')
                    elif item.get('type') == 'pre':
                        text += item.get('text', '')
        
        return text.strip()
    
    def extract_message_metadata(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Извлечение метаданных сообщения"""
        metadata = {
            'id': message.get('id', 0),
            'type': message.get('type', 'unknown'),
            'date': message.get('date', ''),
            'date_unixtime': message.get('date_unixtime', ''),
            'author': message.get('from', message.get('actor', 'Unknown')),
            'author_id': message.get('from_id', message.get('actor_id', '')),
            'edited': message.get('edited', ''),
            'forwarded_from': message.get('forwarded_from', ''),
            'reply_to_message_id': message.get('reply_to_message_id', 0),
            'has_media': False,
            'media_type': None,
            'file_info': {}
        }
        
        # Проверка наличия медиафайлов
        if message.get('photo'):
            metadata['has_media'] = True
            metadata['media_type'] = 'photo'
            metadata['file_info'] = {
                'size': message.get('photo_file_size', 0),
                'width': message.get('width', 0),
                'height': message.get('height', 0)
            }
        elif message.get('file'):
            metadata['has_media'] = True
            metadata['media_type'] = 'file'
            metadata['file_info'] = {
                'name': message.get('file', ''),
                'mime_type': message.get('mime_type', ''),
                'size': message.get('file_size', 0)
            }
        elif message.get('sticker_emoji'):
            metadata['has_media'] = True
            metadata['media_type'] = 'sticker'
            metadata['file_info'] = {
                'emoji': message.get('sticker_emoji', '')
            }
        
        return metadata
    
    def process_forwarded_message(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Обработка пересланных сообщений"""
        forwarded_info = {}
        
        if message.get('forwarded_from'):
            forwarded_info['original_author'] = message.get('forwarded_from')
            forwarded_info['original_date'] = message.get('forwarded_date', '')
            forwarded_info['is_forwarded'] = True
        else:
            forwarded_info['is_forwarded'] = False
        
        return forwarded_info
    
    def is_ai_related(self, text: str) -> bool:
        """Проверка, связано ли сообщение с AI"""
        text_lower = text.lower()
        return any(keyword.lower() in text_lower for keyword in self.ai_keywords)
    
    def extract_links(self, text: str) -> List[str]:
        """Извлечение ссылок из текста"""
        # Регулярное выражение для поиска URL
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        return re.findall(url_pattern, text)
    
    def extract_practical_tips(self, message: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Улучшенное извлечение практических советов с тезисным форматированием"""
        text = self.extract_text_from_message(message)
        tips = []
        
        if not text or len(text) < 30:  # Снижаем минимальную длину
            return tips
        
        # Расширенные индикаторы практических советов
        tip_indicators = {
            'recommendations': [
                'рекомендую', 'советую', 'предлагаю', 'suggest', 'recommend',
                'лучше использовать', 'better to use', 'стоит попробовать'
            ],
            'instructions': [
                'нужно', 'необходимо', 'следует', 'должен', 'need to', 'should',
                'настройте', 'установите', 'configure', 'install', 'setup'
            ],
            'best_practices': [
                'лучше', 'оптимально', 'эффективно', 'практично', 'better',
                'optimal', 'effective', 'practical', 'best practice'
            ],
            'warnings': [
                'осторожно', 'внимание', 'важно', 'не забудьте', 'careful',
                'attention', 'important', 'don\'t forget', 'avoid'
            ],
            'solutions': [
                'решение', 'исправить', 'fix', 'solution', 'workaround',
                'работает', 'works', 'помогает', 'helps'
            ]
        }
        
        text_lower = text.lower()
        
        # Определяем тип совета
        tip_type = 'general'
        for category, indicators in tip_indicators.items():
            if any(indicator in text_lower for indicator in indicators):
                tip_type = category
                break
        
        # Проверяем наличие индикаторов практических советов
        has_tip_indicators = any(
            indicator in text_lower 
            for indicators in tip_indicators.values() 
            for indicator in indicators
        )
        
        # Дополнительные критерии для определения практической ценности
        has_code_examples = any(pattern in text for pattern in ['```', '`', 'function', 'def ', 'class ', '{', '}'])
        has_specific_tools = any(tool.lower() in text_lower for tool in [
            'cursor', 'vscode', 'gpt', 'claude', 'mcp', 'github', 'npm', 'pip'
        ])
        has_numbers_or_versions = bool(re.search(r'\d+\.\d+|\d+%|\d+ [а-яa-z]+', text_lower))
        
        # Определяем, является ли сообщение практическим советом
        is_practical_tip = (
            has_tip_indicators or 
            (has_code_examples and len(text) > 100) or
            (has_specific_tools and len(text) > 80) or
            (has_numbers_or_versions and any(word in text_lower for word in ['настройка', 'конфигурация', 'параметр']))
        )
        
        if is_practical_tip:
            # Форматируем совет в тезисном виде
            formatted_tip = self.format_tip_as_thesis(text, tip_type)
            
            tip = {
                'content': formatted_tip,
                'original_text': text,
                'type': tip_type,
                'source': {
                    'author': message.get('from', 'Unknown'),
                    'date': message.get('date', ''),
                    'message_id': message.get('id', 0),
                    'chat': message.get('chat', 'Unknown')
                },
                'category': self.categorize_content(text),
                'categories': self.get_content_categories(text),
                'relevance_score': self.calculate_relevance_score(text),
                'has_code': has_code_examples,
                'mentions_tools': has_specific_tools
            }
            tips.append(tip)
        
        return tips
    
    def format_tip_as_thesis(self, text: str, tip_type: str) -> str:
        """Форматирование длинного текста в краткий тезис"""
        # Удаляем лишние пробелы и переносы строк
        cleaned_text = re.sub(r'\s+', ' ', text.strip())
        
        # Если текст короткий, возвращаем как есть
        if len(cleaned_text) <= 200:
            return cleaned_text
        
        # Пытаемся найти ключевое предложение с советом
        sentences = re.split(r'[.!?]+', cleaned_text)
        
        # Ищем предложения с ключевыми словами
        key_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 20:
                continue
                
            sentence_lower = sentence.lower()
            if any(keyword in sentence_lower for keyword in [
                'рекомендую', 'советую', 'лучше', 'стоит', 'нужно', 'важно',
                'используйте', 'настройте', 'установите', 'попробуйте'
            ]):
                key_sentences.append(sentence)
        
        # Если нашли ключевые предложения, используем их
        if key_sentences:
            result = '. '.join(key_sentences[:2])  # Берем первые 2 предложения
            if len(result) > 300:
                result = result[:297] + '...'
            return result
        
        # Иначе берем первые предложения до лимита символов
        result = ''
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            if len(result + sentence) > 250:
                break
            result += sentence + '. '
        
        return result.strip() or cleaned_text[:250] + '...'
    
    def calculate_relevance_score(self, text: str) -> float:
        """Расчет релевантности совета (0.0 - 1.0)"""
        score = 0.0
        text_lower = text.lower()
        
        # Базовый балл за AI-ключевые слова
        ai_keywords_count = sum(1 for keyword in self.ai_keywords if keyword.lower() in text_lower)
        score += min(ai_keywords_count * 0.1, 0.3)
        
        # Балл за практические индикаторы
        practical_indicators = [
            'рекомендую', 'советую', 'лучше', 'эффективно', 'работает',
            'используйте', 'настройте', 'попробуйте'
        ]
        practical_count = sum(1 for indicator in practical_indicators if indicator in text_lower)
        score += min(practical_count * 0.15, 0.4)
        
        # Балл за конкретность (упоминание инструментов, версий, команд)
        specificity_patterns = [
            r'\d+\.\d+',  # версии
            r'`[^`]+`',   # код в бэктиках
            r'https?://', # ссылки
            r'npm install', r'pip install', # команды установки
        ]
        specificity_count = sum(1 for pattern in specificity_patterns if re.search(pattern, text))
        score += min(specificity_count * 0.1, 0.3)
        
        return min(score, 1.0)
    
    def categorize_content(self, text: str) -> str:
        """Улучшенная категоризация контента по темам с приоритетами"""
        if not text:
            return 'Общее'
        
        text_lower = text.lower()
        
        # Подсчитываем совпадения для каждой категории
        category_scores = {}
        for category, keywords in self.categories.items():
            score = sum(1 for keyword in keywords if keyword.lower() in text_lower)
            if score > 0:
                category_scores[category] = score
        
        # Возвращаем категорию с наибольшим количеством совпадений
        if category_scores:
            return max(category_scores.items(), key=lambda x: x[1])[0]
        
        return 'Общее'
    
    def get_content_categories(self, text: str) -> List[str]:
        """Получение всех подходящих категорий для контента (может быть несколько)"""
        if not text:
            return ['Общее']
        
        text_lower = text.lower()
        matching_categories = []
        
        for category, keywords in self.categories.items():
            if any(keyword.lower() in text_lower for keyword in keywords):
                matching_categories.append(category)
        
        return matching_categories if matching_categories else ['Общее']
    
    def create_content_filters(self) -> Dict[str, callable]:
        """Создание фильтров для релевантного контента"""
        filters = {}
        
        # Фильтр для практических советов
        filters['practical_tips'] = lambda text: any(
            indicator in text.lower() for indicator in [
                'рекомендую', 'советую', 'лучше', 'стоит', 'нужно', 'важно',
                'полезно', 'эффективно', 'оптимально', 'практично', 'работает',
                'используйте', 'попробуйте', 'настройте', 'установите',
                'recommend', 'suggest', 'better', 'should', 'need', 'important',
                'useful', 'effective', 'optimal', 'practical', 'works',
                'use', 'try', 'configure', 'install'
            ]
        )
        
        # Фильтр для технических деталей
        filters['technical_details'] = lambda text: any(
            indicator in text.lower() for indicator in [
                'конфигурация', 'настройка', 'установка', 'параметр',
                'опция', 'команда', 'скрипт', 'код', 'функция',
                'configuration', 'setup', 'installation', 'parameter',
                'option', 'command', 'script', 'code', 'function'
            ]
        )
        
        # Фильтр для ссылок на ресурсы
        filters['resource_links'] = lambda text: any(
            pattern in text.lower() for pattern in [
                'http', 'github', 'документация', 'руководство', 'tutorial',
                'guide', 'documentation', 'manual', 'readme'
            ]
        )
        
        # Фильтр для вопросов
        filters['questions'] = lambda text: any(
            pattern in text.lower() for pattern in [
                'как', 'что', 'где', 'почему', 'зачем', 'когда',
                'how', 'what', 'where', 'why', 'when', '?'
            ]
        )
        
        return filters
    
    def analyze_message(self, message: Dict[str, Any], chat_name: str):
        """Анализ отдельного сообщения с расширенной обработкой типов"""
        # Обрабатываем только обычные сообщения, пропускаем служебные
        if message.get('type') not in ['message']:
            return
        
        text = self.extract_text_from_message(message)
        metadata = self.extract_message_metadata(message)
        forwarded_info = self.process_forwarded_message(message)
        
        # Статистика
        self.statistics['total_messages'] += 1
        
        # Обрабатываем даже сообщения без текста, если есть файлы
        if not text and not metadata['has_media']:
            return
        
        # Проверяем релевантность для AI-тематики
        is_relevant = False
        if text and self.is_ai_related(text):
            is_relevant = True
        elif metadata['has_media'] and metadata['media_type'] == 'file':
            # Проверяем имена файлов на релевантность
            file_name = metadata['file_info'].get('name', '').lower()
            if any(keyword.lower() in file_name for keyword in self.ai_keywords):
                is_relevant = True
        
        if is_relevant:
            self.statistics['ai_related_messages'] += 1
            
            # Сохраняем сообщение для дальнейшего анализа
            message_data = {
                'text': text,
                'metadata': metadata,
                'forwarded_info': forwarded_info,
                'chat': chat_name,
                'category': self.categorize_content(text) if text else 'Файлы',
                'reactions': message.get('reactions', [])
            }
            self.messages.append(message_data)
            
            # Извлекаем практические советы только из текстовых сообщений
            if text:
                # Добавляем информацию о чате в сообщение для контекста
                message_with_chat = message.copy()
                message_with_chat['chat'] = chat_name
                
                tips = self.extract_practical_tips(message_with_chat)
                self.extracted_tips.extend(tips)
                
                # Извлекаем ссылки
                links = self.extract_links(text)
                for link in links:
                    self.extracted_links.append({
                        'url': link,
                        'source': message_data,
                        'category': self.categorize_content(text)
                    })
    
    def analyze_chat_log(self, file_path: str):
        """Анализ файла с логами чата"""
        print(f"Анализируем файл: {file_path}")
        
        data = self.load_json_file(file_path)
        if not data:
            return
        
        chat_name = data.get('name', 'Unknown Chat')
        messages = data.get('messages', [])
        
        print(f"Чат: {chat_name}")
        print(f"Всего сообщений: {len(messages)}")
        
        for message in messages:
            self.analyze_message(message, chat_name)
    
    def generate_report(self) -> str:
        """Генерация отчета по анализу"""
        report = []
        report.append("# Отчет по анализу JSON логов чатов")
        report.append("")
        
        # Статистика
        report.append("## Общая статистика")
        report.append(f"- Всего сообщений: {self.statistics['total_messages']}")
        report.append(f"- AI-связанных сообщений: {self.statistics['ai_related_messages']}")
        report.append("")
        
        # Категории сообщений
        categories = defaultdict(int)
        for msg in self.messages:
            categories[msg['category']] += 1
        
        report.append("## Распределение по категориям")
        for category, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            report.append(f"- {category}: {count} сообщений")
        report.append("")
        
        # Топ авторов
        authors = defaultdict(int)
        for msg in self.messages:
            author = msg.get('metadata', {}).get('author', 'Unknown')
            authors[author] += 1
        
        report.append("## Топ авторов AI-связанных сообщений")
        for author, count in sorted(authors.items(), key=lambda x: x[1], reverse=True)[:10]:
            report.append(f"- {author}: {count} сообщений")
        report.append("")
        
        # Извлеченные ссылки
        report.append("## Найденные ссылки")
        unique_links = {}
        for link_data in self.extracted_links:
            url = link_data['url']
            if url not in unique_links:
                unique_links[url] = link_data
        
        for url, link_data in list(unique_links.items())[:20]:  # Первые 20 ссылок
            report.append(f"- [{url}]({url}) (Категория: {link_data['category']})")
        report.append("")
        
        # Ключевые паттерны
        report.append("## Ключевые паттерны сообщений")
        
        # Типы сообщений
        message_types = {
            'Вопросы': [],
            'Советы': [],
            'Ссылки на ресурсы': [],
            'Технические детали': []
        }
        
        for msg in self.messages[:50]:  # Анализируем первые 50 сообщений
            text = msg.get('text', '').lower()
            if not text:
                continue
                
            if any(word in text for word in ['как', 'что', 'где', 'почему', '?']):
                message_types['Вопросы'].append(msg)
            elif any(word in text for word in ['рекомендую', 'советую', 'лучше']):
                message_types['Советы'].append(msg)
            elif 'http' in text:
                message_types['Ссылки на ресурсы'].append(msg)
            elif any(word in text for word in ['конфигурация', 'настройка', 'установка']):
                message_types['Технические детали'].append(msg)
        
        for msg_type, msgs in message_types.items():
            report.append(f"### {msg_type} ({len(msgs)} сообщений)")
            for msg in msgs[:3]:  # Показываем первые 3 примера
                text = msg.get('text', '')
                author = msg.get('metadata', {}).get('author', 'Unknown')
                preview = text[:100] + '...' if len(text) > 100 else text
                report.append(f"- {author}: {preview}")
            report.append("")
        
        return '\n'.join(report)
    
    def save_extracted_data(self):
        """Сохранение извлеченных данных в JSON файлы с улучшенной структурой"""
        
        # Сохраняем все AI-связанные сообщения
        with open('extracted_messages.json', 'w', encoding='utf-8') as f:
            json.dump(self.messages, f, ensure_ascii=False, indent=2)
        
        # Сортируем советы по релевантности и сохраняем
        sorted_tips = sorted(self.extracted_tips, key=lambda x: x.get('relevance_score', 0), reverse=True)
        with open('extracted_tips.json', 'w', encoding='utf-8') as f:
            json.dump(sorted_tips, f, ensure_ascii=False, indent=2)
        
        # Сохраняем ссылки
        with open('extracted_links.json', 'w', encoding='utf-8') as f:
            json.dump(self.extracted_links, f, ensure_ascii=False, indent=2)
        
        # Создаем сводку по категориям советов
        tips_by_category = defaultdict(list)
        for tip in sorted_tips:
            tips_by_category[tip['category']].append(tip)
        
        # Сохраняем структурированные советы по категориям
        structured_tips = {
            'summary': {
                'total_tips': len(self.extracted_tips),
                'categories': {cat: len(tips) for cat, tips in tips_by_category.items()},
                'avg_relevance': sum(tip.get('relevance_score', 0) for tip in self.extracted_tips) / len(self.extracted_tips) if self.extracted_tips else 0
            },
            'tips_by_category': dict(tips_by_category)
        }
        
        with open('structured_tips.json', 'w', encoding='utf-8') as f:
            json.dump(structured_tips, f, ensure_ascii=False, indent=2)

def main():
    analyzer = ChatLogAnalyzer()
    
    # Список файлов для анализа
    json_files = [
        'result.json',
        'ChatExport_2025-10-27/result.json',
        'ChatExport_2025-10-26 Конференция по вайбкодингу на 1C/result.json'
    ]
    
    # Анализируем каждый файл
    for file_path in json_files:
        if Path(file_path).exists():
            analyzer.analyze_chat_log(file_path)
        else:
            print(f"Файл не найден: {file_path}")
    
    # Генерируем отчет
    report = analyzer.generate_report()
    
    # Сохраняем отчет
    with open('analysis_report.md', 'w', encoding='utf-8') as f:
        f.write(report)
    
    # Сохраняем извлеченные данные
    analyzer.save_extracted_data()
    
    print("\nАнализ завершен!")
    print("Созданы файлы:")
    print("- analysis_report.md - общий отчет по анализу")
    print("- extracted_messages.json - все AI-связанные сообщения")
    print("- extracted_tips.json - практические советы")
    print("- extracted_links.json - найденные ссылки")

if __name__ == "__main__":
    main()