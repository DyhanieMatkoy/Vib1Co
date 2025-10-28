#!/usr/bin/env python3
"""
Улучшенная организация инструментов по категориям согласно требованиям
"""

import json
import re
from typing import Dict, List, Any
from collections import defaultdict

class ToolCategorizer:
    def __init__(self):
        # Определяем точные категории согласно требованиям
        self.target_categories = {
            'IDE': {
                'description': 'Интегрированные среды разработки и редакторы кода',
                'keywords': [
                    'cursor', 'vscode', 'visual studio code', 'edt', 'конфигуратор',
                    'intellij', 'pycharm', 'webstorm', 'sublime', 'atom', 'vim',
                    'emacs', 'notepad++', 'code editor', 'среда разработки',
                    'редактор кода', 'void', 'zed', 'fleet', 'ide'
                ],
                'domains': ['cursor.com', 'code.visualstudio.com', 'jetbrains.com']
            },
            'MCP': {
                'description': 'MCP серверы, клиенты и связанные проекты',
                'keywords': [
                    'mcp', 'model context protocol', 'mcp-server', 'mcp-client',
                    'mcp-1c', 'mcp-bsl', 'context protocol', 'контекстный протокол',
                    'mcp server', 'mcp проект', 'mcp-'
                ],
                'domains': []
            },
            'Модели ИИ': {
                'description': 'Языковые модели, AI-сервисы и платформы',
                'keywords': [
                    'gpt', 'claude', 'deepseek', 'llama', 'mistral', 'gemini',
                    'chatgpt', 'gpt-4', 'gpt-3.5', 'claude-3', 'anthropic',
                    'openai', 'ollama', 'lm studio', 'local model', 'huggingface',
                    'transformers', 'model', 'модель'
                ],
                'domains': ['openai.com', 'anthropic.com', 'huggingface.co', 'ollama.ai']
            },
            'Библиотеки': {
                'description': 'Программные библиотеки, фреймворки и SDK',
                'keywords': [
                    'langchain', 'llamaindex', 'pytorch', 'tensorflow',
                    'numpy', 'pandas', 'scikit-learn', 'requests', 'fastapi',
                    'flask', 'django', 'react', 'vue', 'angular', 'library',
                    'framework', 'sdk', 'библиотека', 'фреймворк'
                ],
                'domains': ['pypi.org', 'npmjs.com']
            },
            'Прочее': {
                'description': 'Другие инструменты и ресурсы',
                'keywords': [],
                'domains': []
            }
        }
        
        # Специальные правила для более точной категоризации
        self.special_rules = {
            # Конкретные инструменты с известными категориями
            'cursor': 'IDE',
            'vscode': 'IDE',
            'visual studio code': 'IDE',
            'edt': 'IDE',
            'конфигуратор': 'IDE',
            'pycharm': 'IDE',
            'webstorm': 'IDE',
            'intellij': 'IDE',
            
            'claude': 'Модели ИИ',
            'gpt': 'Модели ИИ',
            'chatgpt': 'Модели ИИ',
            'deepseek': 'Модели ИИ',
            'llama': 'Модели ИИ',
            'gemini': 'Модели ИИ',
            'ollama': 'Модели ИИ',
            
            'langchain': 'Библиотеки',
            'pytorch': 'Библиотеки',
            'tensorflow': 'Библиотеки',
            'fastapi': 'Библиотеки',
            'django': 'Библиотеки',
            'react': 'Библиотеки',
        }
        
        # Паттерны для MCP проектов
        self.mcp_patterns = [
            r'mcp-[a-zA-Z0-9-]+',
            r'.*mcp.*server.*',
            r'.*mcp.*client.*',
            r'.*context.*protocol.*'
        ]
    
    def load_tools_data(self) -> List[Dict[str, Any]]:
        """Загрузка данных об инструментах"""
        try:
            with open('extracted_tools_catalog.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('tools', [])
        except FileNotFoundError:
            print("Файл extracted_tools_catalog.json не найден")
            return []
    
    def is_mcp_tool(self, tool_name: str, context: str, url: str) -> bool:
        """Проверка, является ли инструмент MCP-проектом"""
        combined_text = f"{tool_name} {context} {url}".lower()
        
        # Проверяем паттерны MCP
        for pattern in self.mcp_patterns:
            if re.search(pattern, combined_text, re.IGNORECASE):
                return True
        
        # Проверяем ключевые слова MCP
        mcp_keywords = self.target_categories['MCP']['keywords']
        return any(keyword.lower() in combined_text for keyword in mcp_keywords)
    
    def categorize_tool(self, tool: Dict[str, Any]) -> str:
        """Улучшенная категоризация инструмента"""
        tool_name = tool.get('name', '').lower()
        context = tool.get('context', '').lower()
        url = tool.get('url', '').lower()
        description = tool.get('description', '').lower()
        
        # Проверяем специальные правила
        if tool_name in self.special_rules:
            return self.special_rules[tool_name]
        
        # Проверяем MCP проекты отдельно (высокий приоритет)
        if self.is_mcp_tool(tool_name, context, url):
            return 'MCP'
        
        # Объединяем весь текст для анализа
        combined_text = f"{tool_name} {context} {url} {description}"
        
        # Подсчитываем совпадения для каждой категории
        category_scores = {}
        
        for category, config in self.target_categories.items():
            if category == 'Прочее':  # Пропускаем категорию "Прочее" при подсчете
                continue
                
            score = 0
            
            # Проверяем ключевые слова
            for keyword in config['keywords']:
                if keyword.lower() in combined_text:
                    score += 1
            
            # Проверяем домены
            for domain in config['domains']:
                if domain.lower() in url:
                    score += 2  # Домены имеют больший вес
            
            if score > 0:
                category_scores[category] = score
        
        # Возвращаем категорию с наибольшим счетом
        if category_scores:
            return max(category_scores.items(), key=lambda x: x[1])[0]
        
        return 'Прочее'
    
    def add_tool_descriptions(self, tool: Dict[str, Any], category: str) -> Dict[str, Any]:
        """Добавление улучшенных описаний инструментов"""
        tool_name = tool.get('name', '').lower()
        
        # Специальные описания для известных инструментов
        known_descriptions = {
            'cursor': 'AI-powered редактор кода с встроенными возможностями генерации и автодополнения кода',
            'vscode': 'Популярный бесплатный редактор кода от Microsoft с богатой экосистемой расширений',
            'edt': 'Eclipse Development Tools - среда разработки для платформы 1С:Предприятие',
            'конфигуратор': 'Встроенная среда разработки платформы 1С:Предприятие',
            'claude': 'Семейство языковых моделей от Anthropic, известных безопасностью и качеством ответов',
            'gpt': 'Семейство языковых моделей от OpenAI (GPT-3.5, GPT-4), лидеры в области генерации текста',
            'deepseek': 'Открытая языковая модель с отличными возможностями кодогенерации и математических вычислений',
            'ollama': 'Инструмент для простого запуска и управления локальными языковыми моделями',
            'lm studio': 'Графический интерфейс для работы с локальными LLM моделями на персональном компьютере',
            'langchain': 'Популярный фреймворк для разработки приложений с использованием языковых моделей',
            'mcp': 'Model Context Protocol - открытый протокол для предоставления контекста языковым моделям'
        }
        
        # Используем специальное описание если есть
        if tool_name in known_descriptions:
            tool['description'] = known_descriptions[tool_name]
        else:
            # Генерируем описание на основе категории
            category_descriptions = {
                'IDE': 'Интегрированная среда разработки или редактор кода',
                'MCP': 'MCP сервер или компонент для работы с контекстом языковых моделей',
                'Модели ИИ': 'Языковая модель или AI-сервис для генерации текста и кода',
                'Библиотеки': 'Программная библиотека, фреймворк или SDK для разработки',
                'Прочее': 'Инструмент или ресурс для разработки программного обеспечения'
            }
            
            if not tool.get('description') or len(tool.get('description', '')) < 20:
                tool['description'] = category_descriptions.get(category, category_descriptions['Прочее'])
        
        return tool
    
    def organize_tools(self) -> Dict[str, List[Dict[str, Any]]]:
        """Организация инструментов по категориям"""
        tools = self.load_tools_data()
        
        if not tools:
            return {}
        
        print(f"Обрабатываем {len(tools)} инструментов...")
        
        # Перекатегоризируем все инструменты
        categorized = defaultdict(list)
        
        for tool in tools:
            # Определяем новую категорию
            new_category = self.categorize_tool(tool)
            
            # Обновляем категорию в объекте инструмента
            tool['category'] = new_category
            
            # Улучшаем описание
            tool = self.add_tool_descriptions(tool, new_category)
            
            # Добавляем в соответствующую категорию
            categorized[new_category].append(tool)
        
        # Сортируем инструменты в каждой категории по названию
        for category in categorized:
            categorized[category].sort(key=lambda x: x['name'].lower())
        
        return dict(categorized)
    
    def generate_improved_catalog(self, categorized_tools: Dict[str, List[Dict[str, Any]]]) -> str:
        """Генерация улучшенного каталога"""
        catalog = []
        catalog.append("# Каталог инструментов и ресурсов для AI-driven Development")
        catalog.append("")
        catalog.append("Систематизированный каталог всех инструментов, библиотек и ресурсов для разработки с использованием ИИ, извлеченных из анализа логов чатов.")
        catalog.append("")
        
        # Статистика
        total_tools = sum(len(tools) for tools in categorized_tools.values())
        catalog.append("## Общая статистика")
        catalog.append("")
        catalog.append(f"- **Всего инструментов:** {total_tools}")
        catalog.append(f"- **Категорий:** {len(categorized_tools)}")
        catalog.append("")
        
        # Оглавление с описаниями категорий
        catalog.append("## Оглавление")
        catalog.append("")
        
        # Определяем порядок категорий
        category_order = ['IDE', 'MCP', 'Модели ИИ', 'Библиотеки', 'Прочее']
        
        for category in category_order:
            if category in categorized_tools:
                tools_count = len(categorized_tools[category])
                description = self.target_categories[category]['description']
                anchor = category.lower().replace(' ', '-').replace('ё', 'е')
                catalog.append(f"- **[{category}](#{anchor})** ({tools_count} инструментов) - {description}")
        catalog.append("")
        
        # Разделы по категориям
        for category in category_order:
            if category not in categorized_tools:
                continue
                
            tools = categorized_tools[category]
            catalog.append(f"## {category}")
            catalog.append("")
            catalog.append(f"*{self.target_categories[category]['description']}*")
            catalog.append("")
            
            for i, tool in enumerate(tools, 1):
                catalog.append(f"### {i}. {tool['name']}")
                catalog.append("")
                
                # Описание
                catalog.append(f"**Описание:** {tool['description']}")
                catalog.append("")
                
                # Ссылка (если есть)
                if tool.get('url'):
                    catalog.append(f"**Ссылка:** [{tool['url']}]({tool['url']})")
                    catalog.append("")
                
                # Источник
                source = tool.get('source', {})
                author = source.get('author', 'Unknown')
                date = source.get('date', '')
                if date:
                    # Форматируем дату
                    try:
                        from datetime import datetime
                        dt = datetime.fromisoformat(date.replace('Z', '+00:00'))
                        formatted_date = dt.strftime('%d.%m.%Y')
                    except:
                        formatted_date = date
                    catalog.append(f"**Источник:** {author} ({formatted_date})")
                else:
                    catalog.append(f"**Источник:** {author}")
                catalog.append("")
                
                # Контекст упоминания (сокращенный)
                if tool.get('context'):
                    context = tool['context']
                    if len(context) > 200:
                        context = context[:200] + '...'
                    catalog.append(f"**Контекст упоминания:**")
                    catalog.append(f"> {context}")
                    catalog.append("")
                
                catalog.append("---")
                catalog.append("")
        
        return '\n'.join(catalog)
    
    def save_results(self, categorized_tools: Dict[str, List[Dict[str, Any]]]):
        """Сохранение результатов"""
        # Сохраняем улучшенную категоризацию
        with open('tools_by_categories_improved.json', 'w', encoding='utf-8') as f:
            json.dump(categorized_tools, f, ensure_ascii=False, indent=2)
        
        # Генерируем и сохраняем улучшенный каталог
        catalog_md = self.generate_improved_catalog(categorized_tools)
        with open('tools_and_resources_catalog_final.md', 'w', encoding='utf-8') as f:
            f.write(catalog_md)
        
        # Обновляем основной файл каталога
        with open('extracted_tools_catalog.json', 'r', encoding='utf-8') as f:
            original_data = json.load(f)
        
        # Обновляем инструменты с новой категоризацией
        all_tools = []
        for category_tools in categorized_tools.values():
            all_tools.extend(category_tools)
        
        original_data['tools'] = all_tools
        original_data['statistics']['by_category'] = {
            cat: len(tools) for cat, tools in categorized_tools.items()
        }
        
        with open('extracted_tools_catalog.json', 'w', encoding='utf-8') as f:
            json.dump(original_data, f, ensure_ascii=False, indent=2)
    
    def print_statistics(self, categorized_tools: Dict[str, List[Dict[str, Any]]]):
        """Вывод статистики"""
        print("\n=== Статистика улучшенной категоризации ===")
        
        total_tools = sum(len(tools) for tools in categorized_tools.values())
        print(f"Всего инструментов: {total_tools}")
        
        print("\nРаспределение по категориям:")
        category_order = ['IDE', 'MCP', 'Модели ИИ', 'Библиотеки', 'Прочее']
        
        for category in category_order:
            if category in categorized_tools:
                count = len(categorized_tools[category])
                percentage = (count / total_tools * 100) if total_tools > 0 else 0
                print(f"  {category}: {count} инструментов ({percentage:.1f}%)")
        
        # Показываем примеры из каждой категории
        print("\nПримеры инструментов по категориям:")
        for category in category_order:
            if category in categorized_tools and categorized_tools[category]:
                tools = categorized_tools[category]
                examples = [tool['name'] for tool in tools[:3]]
                print(f"  {category}: {', '.join(examples)}")

def main():
    categorizer = ToolCategorizer()
    
    # Организуем инструменты по категориям
    categorized_tools = categorizer.organize_tools()
    
    if not categorized_tools:
        print("Нет данных для обработки")
        return
    
    # Сохраняем результаты
    categorizer.save_results(categorized_tools)
    
    # Выводим статистику
    categorizer.print_statistics(categorized_tools)
    
    print("\n=== Файлы обновлены ===")
    print("- tools_by_categories_improved.json - улучшенная категоризация")
    print("- tools_and_resources_catalog_final.md - финальный каталог")
    print("- extracted_tools_catalog.json - обновлен с новой категоризацией")

if __name__ == "__main__":
    main()