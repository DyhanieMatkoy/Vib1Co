#!/usr/bin/env python3
"""
Извлечение инструментов и ресурсов из JSON логов чатов для создания каталога
"""

import json
import re
from pathlib import Path
from typing import Dict, List, Any, Set
from collections import defaultdict
from urllib.parse import urlparse

class ToolsAndResourcesExtractor:
    def __init__(self):
        # Определяем категории инструментов
        self.tool_categories = {
            'IDE': {
                'keywords': [
                    'cursor', 'vscode', 'visual studio code', 'edt', 'конфигуратор',
                    'intellij', 'pycharm', 'webstorm', 'sublime', 'atom', 'vim',
                    'emacs', 'notepad++', 'code editor', 'среда разработки',
                    'редактор кода', 'void', 'zed', 'fleet'
                ],
                'patterns': [
                    r'cursor\.com', r'code\.visualstudio\.com', r'jetbrains\.com'
                ]
            },
            'MCP': {
                'keywords': [
                    'mcp', 'model context protocol', 'mcp-server', 'mcp-client',
                    'mcp-1c', 'mcp-bsl', 'context protocol', 'контекстный протокол',
                    'mcp server', 'mcp проект'
                ],
                'patterns': [
                    r'mcp-[a-zA-Z0-9-]+', r'github\.com/[^/]+/mcp-'
                ]
            },
            'Модели ИИ': {
                'keywords': [
                    'gpt', 'claude', 'deepseek', 'llama', 'mistral', 'gemini',
                    'chatgpt', 'gpt-4', 'gpt-3.5', 'claude-3', 'anthropic',
                    'openai', 'ollama', 'lm studio', 'local model'
                ],
                'patterns': [
                    r'gpt-\d+', r'claude-\d+', r'llama-\d+', r'deepseek-\w+'
                ]
            },
            'Библиотеки': {
                'keywords': [
                    'langchain', 'llamaindex', 'transformers', 'pytorch', 'tensorflow',
                    'numpy', 'pandas', 'scikit-learn', 'huggingface', 'openai-python',
                    'anthropic-sdk', 'requests', 'fastapi', 'flask', 'django'
                ],
                'patterns': [
                    r'pip install [a-zA-Z0-9-_]+', r'npm install [a-zA-Z0-9-_]+',
                    r'github\.com/[^/]+/[a-zA-Z0-9-_]+'
                ]
            },
            'Облачные сервисы': {
                'keywords': [
                    'aws', 'azure', 'gcp', 'google cloud', 'runpod', 'vast.ai',
                    'lambda labs', 'paperspace', 'colab', 'kaggle', 'huggingface spaces'
                ],
                'patterns': [
                    r'aws\.amazon\.com', r'azure\.microsoft\.com', r'cloud\.google\.com'
                ]
            },
            'Инструменты разработки': {
                'keywords': [
                    'git', 'github', 'gitlab', 'docker', 'kubernetes', 'ansible',
                    'terraform', 'jenkins', 'github actions', 'ci/cd', 'devops'
                ],
                'patterns': [
                    r'github\.com/[^/]+/[^/\s]+', r'gitlab\.com/[^/]+/[^/\s]+'
                ]
            },
            'Локальные инструменты': {
                'keywords': [
                    'ollama', 'lm studio', 'text-generation-webui', 'koboldai',
                    'llama.cpp', 'vllm', 'exllama', 'ggml', 'gguf', 'gptq'
                ],
                'patterns': [
                    r'ollama\.ai', r'lmstudio\.ai'
                ]
            },
            'Прочее': {
                'keywords': [
                    'postman', 'insomnia', 'swagger', 'api', 'rest', 'graphql',
                    'database', 'postgresql', 'mysql', 'mongodb', 'redis'
                ],
                'patterns': []
            }
        }
        
        # Паттерны для извлечения ссылок и упоминаний
        self.url_pattern = re.compile(r'https?://[^\s<>"{}|\\^`\[\]]+')
        self.github_pattern = re.compile(r'github\.com/([^/\s]+)/([^/\s]+)')
        self.tool_mention_pattern = re.compile(r'\b([A-Z][a-zA-Z0-9]*(?:\s+[A-Z][a-zA-Z0-9]*)*)\b')
        
        # Результаты извлечения
        self.extracted_tools = []
        self.tool_mentions = defaultdict(int)
        self.github_repos = []
        self.web_resources = []
        
    def load_existing_data(self):
        """Загрузка уже извлеченных данных"""
        try:
            with open('extracted_links.json', 'r', encoding='utf-8') as f:
                self.existing_links = json.load(f)
        except FileNotFoundError:
            self.existing_links = []
            
        try:
            with open('extracted_messages.json', 'r', encoding='utf-8') as f:
                self.existing_messages = json.load(f)
        except FileNotFoundError:
            self.existing_messages = []
    
    def categorize_tool(self, tool_name: str, context: str = "") -> str:
        """Определение категории инструмента"""
        tool_lower = tool_name.lower()
        context_lower = context.lower()
        combined_text = f"{tool_lower} {context_lower}"
        
        # Проверяем каждую категорию
        for category, config in self.tool_categories.items():
            # Проверяем ключевые слова
            for keyword in config['keywords']:
                if keyword.lower() in combined_text:
                    return category
            
            # Проверяем паттерны
            for pattern in config['patterns']:
                if re.search(pattern, combined_text, re.IGNORECASE):
                    return category
        
        return 'Прочее'
    
    def extract_github_info(self, url: str) -> Dict[str, str]:
        """Извлечение информации о GitHub репозитории"""
        match = self.github_pattern.search(url)
        if match:
            owner, repo = match.groups()
            return {
                'owner': owner,
                'repository': repo,
                'full_name': f"{owner}/{repo}",
                'url': url
            }
        return {}
    
    def get_tool_description(self, tool_name: str, context: str, category: str) -> str:
        """Генерация описания инструмента на основе контекста"""
        context_lower = context.lower()
        tool_lower = tool_name.lower()
        
        # Специфичные описания для известных инструментов
        known_descriptions = {
            'cursor': 'AI-powered code editor с встроенными возможностями генерации кода',
            'vscode': 'Популярный редактор кода от Microsoft с поддержкой расширений',
            'claude': 'Языковая модель от Anthropic для генерации текста и кода',
            'gpt': 'Семейство языковых моделей от OpenAI',
            'deepseek': 'Открытая языковая модель с хорошими возможностями кодогенерации',
            'ollama': 'Инструмент для запуска локальных языковых моделей',
            'lm studio': 'Графический интерфейс для работы с локальными LLM',
            'langchain': 'Фреймворк для разработки приложений с языковыми моделями',
            'mcp': 'Model Context Protocol - протокол для предоставления контекста LLM'
        }
        
        if tool_lower in known_descriptions:
            return known_descriptions[tool_lower]
        
        # Генерируем описание на основе контекста и категории
        if category == 'IDE':
            return f"Среда разработки или редактор кода"
        elif category == 'MCP':
            return f"MCP сервер или компонент для работы с контекстом"
        elif category == 'Модели ИИ':
            return f"Языковая модель или AI-сервис"
        elif category == 'Библиотеки':
            return f"Программная библиотека или фреймворк"
        elif category == 'Облачные сервисы':
            return f"Облачный сервис или платформа"
        elif category == 'Инструменты разработки':
            return f"Инструмент для разработки или DevOps"
        elif category == 'Локальные инструменты':
            return f"Инструмент для локального запуска AI-моделей"
        else:
            return f"Инструмент или ресурс для разработки"
    
    def extract_tools_from_text(self, text: str, source_info: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Извлечение инструментов из текста"""
        tools = []
        text_lower = text.lower()
        
        # Извлекаем URL
        urls = self.url_pattern.findall(text)
        for url in urls:
            parsed_url = urlparse(url)
            domain = parsed_url.netloc.lower()
            
            # Определяем название инструмента из URL
            tool_name = ""
            if 'github.com' in domain:
                github_info = self.extract_github_info(url)
                if github_info:
                    tool_name = github_info['repository']
                    self.github_repos.append({
                        **github_info,
                        'source': source_info,
                        'context': text[:200] + '...' if len(text) > 200 else text
                    })
            else:
                # Извлекаем название из домена
                domain_parts = domain.split('.')
                if len(domain_parts) >= 2:
                    tool_name = domain_parts[-2]  # Берем основную часть домена
            
            if tool_name:
                category = self.categorize_tool(tool_name, text)
                description = self.get_tool_description(tool_name, text, category)
                
                tools.append({
                    'name': tool_name,
                    'type': 'web_resource',
                    'category': category,
                    'url': url,
                    'description': description,
                    'source': source_info,
                    'context': text[:300] + '...' if len(text) > 300 else text
                })
        
        # Извлекаем упоминания инструментов по ключевым словам
        for category, config in self.tool_categories.items():
            for keyword in config['keywords']:
                if keyword.lower() in text_lower:
                    # Проверяем, не добавили ли мы уже этот инструмент
                    existing_names = [t['name'].lower() for t in tools]
                    if keyword.lower() not in existing_names:
                        description = self.get_tool_description(keyword, text, category)
                        
                        tools.append({
                            'name': keyword,
                            'type': 'mentioned_tool',
                            'category': category,
                            'url': '',
                            'description': description,
                            'source': source_info,
                            'context': text[:300] + '...' if len(text) > 300 else text
                        })
                        
                        # Увеличиваем счетчик упоминаний
                        self.tool_mentions[keyword] += 1
        
        return tools
    
    def process_existing_data(self):
        """Обработка уже извлеченных данных"""
        print("Обрабатываем существующие данные...")
        
        # Обрабатываем ссылки
        for link_data in self.existing_links:
            url = link_data.get('url', '')
            source = link_data.get('source', {})
            
            if url:
                parsed_url = urlparse(url)
                domain = parsed_url.netloc.lower()
                
                # Определяем название инструмента
                tool_name = ""
                if 'github.com' in domain:
                    github_info = self.extract_github_info(url)
                    if github_info:
                        tool_name = github_info['repository']
                else:
                    domain_parts = domain.split('.')
                    if len(domain_parts) >= 2:
                        tool_name = domain_parts[-2]
                
                if tool_name:
                    context = source.get('text', '')
                    category = self.categorize_tool(tool_name, context)
                    description = self.get_tool_description(tool_name, context, category)
                    
                    source_info = {
                        'author': source.get('metadata', {}).get('author', 'Unknown'),
                        'date': source.get('metadata', {}).get('date', ''),
                        'message_id': source.get('metadata', {}).get('id', 0),
                        'chat': source.get('chat', 'Unknown')
                    }
                    
                    self.extracted_tools.append({
                        'name': tool_name,
                        'type': 'web_resource',
                        'category': category,
                        'url': url,
                        'description': description,
                        'source': source_info,
                        'context': context[:300] + '...' if len(context) > 300 else context
                    })
        
        # Обрабатываем сообщения для поиска упоминаний инструментов
        for message in self.existing_messages:
            text = message.get('text', '')
            if not text:
                continue
                
            source_info = {
                'author': message.get('metadata', {}).get('author', 'Unknown'),
                'date': message.get('metadata', {}).get('date', ''),
                'message_id': message.get('metadata', {}).get('id', 0),
                'chat': message.get('chat', 'Unknown')
            }
            
            tools = self.extract_tools_from_text(text, source_info)
            self.extracted_tools.extend(tools)
    
    def deduplicate_tools(self):
        """Удаление дубликатов инструментов"""
        seen_tools = {}
        unique_tools = []
        
        for tool in self.extracted_tools:
            # Создаем ключ для идентификации дубликатов
            key = f"{tool['name'].lower()}_{tool['category']}"
            
            if key not in seen_tools:
                seen_tools[key] = tool
                unique_tools.append(tool)
            else:
                # Если инструмент уже есть, обновляем информацию
                existing = seen_tools[key]
                
                # Добавляем URL если его не было
                if not existing.get('url') and tool.get('url'):
                    existing['url'] = tool['url']
                
                # Улучшаем описание если новое длиннее
                if len(tool.get('description', '')) > len(existing.get('description', '')):
                    existing['description'] = tool['description']
                
                # Добавляем контекст если его больше
                if len(tool.get('context', '')) > len(existing.get('context', '')):
                    existing['context'] = tool['context']
        
        self.extracted_tools = unique_tools
    
    def organize_by_categories(self) -> Dict[str, List[Dict[str, Any]]]:
        """Организация инструментов по категориям"""
        categorized = defaultdict(list)
        
        for tool in self.extracted_tools:
            category = tool.get('category', 'Прочее')
            categorized[category].append(tool)
        
        # Сортируем инструменты в каждой категории по названию
        for category in categorized:
            categorized[category].sort(key=lambda x: x['name'].lower())
        
        return dict(categorized)
    
    def generate_tools_catalog(self) -> str:
        """Генерация каталога инструментов в формате Markdown"""
        catalog = []
        catalog.append("# Каталог инструментов и ресурсов")
        catalog.append("")
        catalog.append("Систематизированный каталог всех инструментов, библиотек и ресурсов, упомянутых в логах чатов.")
        catalog.append("")
        
        categorized_tools = self.organize_by_categories()
        
        # Добавляем оглавление
        catalog.append("## Оглавление")
        catalog.append("")
        for category in sorted(categorized_tools.keys()):
            tools_count = len(categorized_tools[category])
            catalog.append(f"- [{category}](#{category.lower().replace(' ', '-')}) ({tools_count} инструментов)")
        catalog.append("")
        
        # Добавляем разделы по категориям
        for category in sorted(categorized_tools.keys()):
            tools = categorized_tools[category]
            catalog.append(f"## {category}")
            catalog.append("")
            
            for tool in tools:
                catalog.append(f"### {tool['name']}")
                catalog.append("")
                catalog.append(f"**Описание:** {tool['description']}")
                catalog.append("")
                
                if tool.get('url'):
                    catalog.append(f"**Ссылка:** [{tool['url']}]({tool['url']})")
                    catalog.append("")
                
                catalog.append(f"**Источник:** {tool['source']['author']} ({tool['source']['date']})")
                catalog.append("")
                
                if tool.get('context'):
                    catalog.append(f"**Контекст упоминания:**")
                    catalog.append(f"> {tool['context']}")
                    catalog.append("")
                
                catalog.append("---")
                catalog.append("")
        
        return '\n'.join(catalog)
    
    def save_results(self):
        """Сохранение результатов"""
        # Сохраняем полный список инструментов
        with open('extracted_tools_catalog.json', 'w', encoding='utf-8') as f:
            json.dump({
                'tools': self.extracted_tools,
                'github_repositories': self.github_repos,
                'statistics': {
                    'total_tools': len(self.extracted_tools),
                    'by_category': {cat: len(tools) for cat, tools in self.organize_by_categories().items()},
                    'github_repos': len(self.github_repos),
                    'most_mentioned': dict(sorted(self.tool_mentions.items(), key=lambda x: x[1], reverse=True)[:10])
                }
            }, f, ensure_ascii=False, indent=2)
        
        # Сохраняем каталог в Markdown
        catalog_md = self.generate_tools_catalog()
        with open('tools_and_resources_catalog.md', 'w', encoding='utf-8') as f:
            f.write(catalog_md)
        
        # Сохраняем организованные по категориям инструменты
        categorized = self.organize_by_categories()
        with open('tools_by_categories.json', 'w', encoding='utf-8') as f:
            json.dump(categorized, f, ensure_ascii=False, indent=2)
    
    def print_statistics(self):
        """Вывод статистики"""
        print("\n=== Статистика извлечения инструментов ===")
        print(f"Всего найдено инструментов: {len(self.extracted_tools)}")
        print(f"GitHub репозиториев: {len(self.github_repos)}")
        
        categorized = self.organize_by_categories()
        print("\nРаспределение по категориям:")
        for category, tools in sorted(categorized.items(), key=lambda x: len(x[1]), reverse=True):
            print(f"  {category}: {len(tools)} инструментов")
        
        print("\nТоп-10 наиболее упоминаемых инструментов:")
        for tool, count in sorted(self.tool_mentions.items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"  {tool}: {count} упоминаний")

def main():
    extractor = ToolsAndResourcesExtractor()
    
    # Загружаем существующие данные
    extractor.load_existing_data()
    
    # Обрабатываем данные
    extractor.process_existing_data()
    
    # Удаляем дубликаты
    extractor.deduplicate_tools()
    
    # Сохраняем результаты
    extractor.save_results()
    
    # Выводим статистику
    extractor.print_statistics()
    
    print("\n=== Файлы созданы ===")
    print("- extracted_tools_catalog.json - полный каталог инструментов")
    print("- tools_and_resources_catalog.md - каталог в формате Markdown")
    print("- tools_by_categories.json - инструменты по категориям")

if __name__ == "__main__":
    main()