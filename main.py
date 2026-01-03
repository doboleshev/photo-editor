import flet as ft
from PIL import Image, ImageFilter, ImageEnhance
import io
import base64
import os


def main(page: ft.Page):
    print("DEBUG: Функция main() вызвана")  # Отладочный вывод
    page.title = "Photo Editor"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = ft.colors.GREY_400  # Устанавливаем цвет фона страницы
    # Включаем прокрутку страницы
    try:
        page.scroll = ft.ScrollMode.AUTO
    except:
        pass
    print("DEBUG: Настройки страницы установлены")  # Отладочный вывод
    
    # Определяем, мобильное ли устройство
    def is_mobile():
        # Проверяем ширину экрана (мобильные обычно < 768px)
        try:
            if page.width and page.width > 0:
                return page.width < 768
        except:
            pass
        # Если ширина не определена, проверяем высоту (мобильные обычно < 1024px)
        try:
            if page.height and page.height > 0:
                return page.height < 1024
        except:
            pass
        # По умолчанию предполагаем мобильное устройство для безопасности
        return True
    
    # Адаптивные размеры (для десктопа и мобильных)
    def get_image_size():
        mobile = is_mobile()
        if mobile:
            # Для мобильных - используем меньшие размеры
            screen_w = page.width if (page.width and page.width > 0) else 400
            screen_h = page.height if (page.height and page.height > 0) else 600
            # Размеры для мобильных - не больше экрана, но достаточно большие для видимости
            img_w = min(screen_w - 40, 320)
            img_h = min(screen_h - 350, 320)  # Оставляем место для фильтров
            return max(img_w, 250), max(img_h, 250)  # Минимум 250x250 для видимости
        else:
            return 500, 500
    
    def get_image_container_size():
        mobile = is_mobile()
        if mobile:
            screen_w = page.width if (page.width and page.width > 0) else 400
            screen_h = page.height if (page.height and page.height > 0) else 600
            # Размеры контейнера для мобильных - немного больше изображения
            img_w, img_h = get_image_size()
            return img_w + 20, img_h + 20
        else:
            return 550, 550
    
    def get_filters_width():
        mobile = is_mobile()
        if mobile:
            screen_w = page.width if page.width else 400
            return min(screen_w - 40, 300)
        else:
            return 250

    # Переменные для хранения изображений
    current_image = None
    original_image = None
    filter_processing = False  # Флаг для предотвращения повторных нажатий

    # Создаем виджеты с улучшенным дизайном (адаптивные размеры)
    # Используем начальные размеры, которые будут обновлены при загрузке
    img_width, img_height = get_image_size()
    container_width, container_height = get_image_container_size()
    
    image_container = ft.Container(
        content=ft.Image(
            visible=False,
            width=img_width,
            height=img_height,
            fit=ft.ImageFit.CONTAIN,  # CONTAIN чтобы изображение помещалось в контейнер
            border_radius=15
        ),
        width=container_width,
        height=container_height,
        alignment=ft.alignment.center,
        bgcolor=ft.colors.WHITE,
        border_radius=20,
        shadow=ft.BoxShadow(
            spread_radius=1,
            blur_radius=15,
            color=ft.colors.BLACK54,
            offset=ft.Offset(0, 0),
        ),
        margin=ft.margin.symmetric(vertical=10),
        visible=True  # Делаем контейнер видимым сразу (фон будет виден)
    )

    status_text = ft.Text(
        "",
        size=16,
        color=ft.colors.GREY_700,
        weight=ft.FontWeight.W_500
    )

    def handle_file_pick(e: ft.FilePickerResultEvent):
        nonlocal current_image, original_image
        if not e.files or len(e.files) == 0:
            status_text.value = "Файл не выбран"
            page.update()
            return

        try:
            # В веб-режиме получаем файл через upload
            file_info = e.files[0]
            file_name = file_info.name
            
            # Создаем URL для загрузки
            upload_url = page.get_upload_url(file_name, 600)
            
            if not upload_url:
                status_text.value = f"Не удалось создать URL для загрузки: {file_name}"
                page.update()
                return
            
            # Запускаем загрузку
            file_picker.upload([ft.FilePickerUploadFile(
                file_name,
                upload_url=upload_url
            )])
            status_text.value = f"Загрузка: {file_name}..."
            page.update()

        except Exception as ex:
            import traceback
            error_details = traceback.format_exc()
            status_text.value = f"Ошибка: {ex}"
            print(f"Ошибка выбора файла: {error_details}")  # Для отладки
            page.update()

    def handle_upload_complete(e: ft.FilePickerUploadEvent):
        nonlocal current_image, original_image
        try:
            # В веб-режиме FilePickerUploadEvent имеет file_name, а не files
            if hasattr(e, 'error') and e.error:
                status_text.value = f"Ошибка загрузки: {e.error}"
                page.update()
                return
            
            # Проверяем, что загрузка завершена (progress == 1.0)
            if hasattr(e, 'progress') and e.progress < 1.0:
                # Загрузка еще идет - показываем прогресс
                file_name = getattr(e, 'file_name', 'файл')
                status_text.value = f"Загрузка {file_name}: {int(e.progress * 100)}%"
                page.update()
                return
            
            # Загрузка завершена
            file_name = getattr(e, 'file_name', None)
            if not file_name:
                status_text.value = "Имя файла не определено"
                page.update()
                return
            
            # Получаем путь к загруженному файлу
            # В веб-режиме Flet сохраняет файлы в директорию, указанную в FLET_UPLOAD_ROOT_DIR
            # или в стандартную директорию uploads
            upload_path = None
            
            try:
                # Пробуем получить путь из переменной окружения
                upload_root = os.environ.get("FLET_UPLOAD_ROOT_DIR", None)
                if upload_root and os.path.exists(upload_root):
                    upload_path = os.path.join(upload_root, file_name)
                else:
                    # Используем стандартную директорию uploads
                    uploads_dir = os.path.join(os.getcwd(), "uploads")
                    if os.path.exists(uploads_dir):
                        upload_path = os.path.join(uploads_dir, file_name)
                    else:
                        # Пробуем временную директорию
                        import tempfile
                        temp_dir = tempfile.gettempdir()
                        upload_path = os.path.join(temp_dir, file_name)
            except Exception as path_ex:
                status_text.value = f"Ошибка получения пути: {path_ex}"
                page.update()
                return
            
            # Ждем немного, чтобы файл точно был записан на диск
            import time
            time.sleep(0.5)
            
            # Пробуем найти файл - Flet может сохранить его с другим именем или в поддиректории
            found_path = None
            if upload_path and os.path.exists(upload_path):
                found_path = upload_path
            else:
                # Ищем файл в директории uploads (может быть в поддиректориях)
                upload_root = os.environ.get("FLET_UPLOAD_ROOT_DIR", os.path.join(os.getcwd(), "uploads"))
                if os.path.exists(upload_root):
                    # Ищем файл по имени в директории и поддиректориях
                    for root, dirs, files in os.walk(upload_root):
                        for f in files:
                            if f == file_name or f.startswith(file_name):
                                found_path = os.path.join(root, f)
                                break
                        if found_path:
                            break
            
            if found_path and os.path.exists(found_path):
                # Загружаем изображение
                current_image = Image.open(found_path)
                original_image = current_image.copy()

                # Обновляем отображение
                print(f"DEBUG: Загружено изображение {file_name}, размер: {current_image.size}")  # Отладка
                print(f"DEBUG: is_mobile() = {is_mobile()}, page.width = {page.width}, page.height = {page.height}")  # Отладка
                update_display(current_image)
                filters_container.visible = True
                save_container.visible = True
                image_container.visible = True  # Убеждаемся, что контейнер видим
                print(f"DEBUG: image_container.visible = {image_container.visible}, image_container.content.visible = {image_container.content.visible if image_container.content else 'N/A'}")  # Отладка
                status_text.value = f"Загружено: {file_name}"
                page.update()
            else:
                # Показываем детали для отладки
                upload_root = os.environ.get("FLET_UPLOAD_ROOT_DIR", os.path.join(os.getcwd(), "uploads"))
                status_text.value = f"Файл не найден: {file_name}. Искали в: {upload_root}"
                page.update()

        except Exception as ex:
            import traceback
            error_details = traceback.format_exc()
            status_text.value = f"Ошибка загрузки: {ex}"
            print(f"Ошибка загрузки файла: {error_details}")  # Для отладки
            page.update()

    def update_display(img):
        try:
            # Обновляем размеры для адаптивности (на случай изменения размера экрана)
            img_w, img_h = get_image_size()
            cont_w, cont_h = get_image_container_size()
            
            # Обновляем размеры контейнера и изображения
            if image_container.content:
                image_container.content.width = img_w
                image_container.content.height = img_h
            image_container.width = cont_w
            image_container.height = cont_h
            
            # Убеждаемся, что контейнер видим и имеет правильные размеры
            image_container.visible = True
            # Для мобильных убеждаемся, что контейнер не слишком большой
            mobile = is_mobile()
            if mobile:
                # Ограничиваем максимальные размеры для мобильных
                max_w = page.width - 40 if (page.width and page.width > 0) else 340
                max_h = page.height - 300 if (page.height and page.height > 0) else 400
                cont_w = min(cont_w, max_w)
                cont_h = min(cont_h, max_h)
                image_container.width = cont_w
                image_container.height = cont_h
                if image_container.content:
                    image_container.content.width = min(img_w, max_w - 20)
                    image_container.content.height = min(img_h, max_h - 20)
            
            # Конвертируем изображение в base64
            # Для мобильных устройств можно уменьшить качество для экономии памяти
            if mobile:
                # Для мобильных - немного уменьшаем качество
                buf = io.BytesIO()
                # Уменьшаем размер изображения для мобильных, если оно слишком большое
                max_size = 800  # Максимальный размер для мобильных
                if img.width > max_size or img.height > max_size:
                    ratio = min(max_size / img.width, max_size / img.height)
                    new_size = (int(img.width * ratio), int(img.height * ratio))
                    img = img.resize(new_size, Image.Resampling.LANCZOS)
                img.save(buf, format='PNG', optimize=True)
            else:
                buf = io.BytesIO()
                img.save(buf, format='PNG')
            
            img_base64 = base64.b64encode(
                buf.getvalue()
            ).decode()

            # Обновляем изображение
            image_container.content.src_base64 = img_base64
            image_container.content.visible = True
            page.update()

        except Exception as ex:
            status_text.value = f"Ошибка отображения: {ex}"
            print(f"Ошибка update_display: {ex}")  # Для отладки
            page.update()

    def apply_filter(filter_func, filter_name):
        nonlocal current_image, filter_processing
        if filter_processing:
            # Если фильтр уже обрабатывается, игнорируем повторное нажатие
            return
        if current_image:
            filter_processing = True
            try:
                # Проверяем, что изображение валидное
                if not hasattr(current_image, 'mode') or not hasattr(current_image, 'size'):
                    status_text.value = "Ошибка: неверный формат изображения"
                    page.update()
                    filter_processing = False
                    return
                
                # Применяем фильтр к копии изображения для безопасности
                filtered_image = filter_func(current_image.copy())
                
                # Проверяем, что результат валидный
                if filtered_image is None:
                    status_text.value = f"Ошибка: фильтр {filter_name} вернул None"
                    page.update()
                    filter_processing = False
                    return
                
                # Проверяем, что результат - валидное изображение
                if not hasattr(filtered_image, 'mode') or not hasattr(filtered_image, 'size'):
                    status_text.value = f"Ошибка: фильтр {filter_name} вернул неверный результат"
                    page.update()
                    filter_processing = False
                    return
                
                # Обновляем изображение
                current_image = filtered_image
                update_display(current_image)
                status_text.value = f"Применен фильтр: {filter_name}"
                page.update()
            except Exception as ex:
                import traceback
                error_details = traceback.format_exc()
                status_text.value = f"Ошибка фильтра {filter_name}: {str(ex)}"
                print(f"Ошибка применения фильтра: {error_details}")  # Для отладки
                try:
                    page.update()
                except:
                    pass  # Игнорируем ошибки обновления страницы
            finally:
                filter_processing = False  # Сбрасываем флаг в любом случае

    # Функции фильтров
    def bw_filter(img):
        return img.convert("L")

    def blur_filter(img):
        # Используем GaussianBlur для более заметного эффекта размытия
        # Применяем фильтр несколько раз для усиления эффекта
        blurred = img.filter(ImageFilter.GaussianBlur(radius=5))
        return blurred

    def rotate_filter(img):
        return img.rotate(90, expand=True)

    def contrast_filter(img):
        enhancer = ImageEnhance.Contrast(img)
        return enhancer.enhance(1.8)

    def sharpness_filter(img):
        enhancer = ImageEnhance.Sharpness(img)
        # Ограничиваем резкость до разумного значения (1.0 - без изменений, 2.0 - умеренная резкость)
        # Применяем только один раз, чтобы избежать накопления эффекта
        return enhancer.enhance(1.5)

    def brightness_filter(img):
        enhancer = ImageEnhance.Brightness(img)
        return enhancer.enhance(1.3)
    
    def sepia_filter(img):
        """Эффект сепии (старинное фото)"""
        # Конвертируем в RGB если нужно
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Применяем сепию
        width, height = img.size
        pixels = img.load()
        
        for py in range(height):
            for px in range(width):
                r, g, b = pixels[px, py]
                
                # Формула сепии
                tr = int(0.393 * r + 0.769 * g + 0.189 * b)
                tg = int(0.349 * r + 0.686 * g + 0.168 * b)
                tb = int(0.272 * r + 0.534 * g + 0.131 * b)
                
                pixels[px, py] = (min(255, tr), min(255, tg), min(255, tb))
        
        return img
    
    def negative_filter(img):
        """Негатив/Инверсия цветов"""
        from PIL import ImageOps
        return ImageOps.invert(img.convert('RGB'))
    
    def saturation_filter(img):
        """Увеличение насыщенности цветов"""
        enhancer = ImageEnhance.Color(img)
        return enhancer.enhance(1.5)
    
    def edge_filter(img):
        """Эффект края/контура"""
        try:
            # Убеждаемся, что изображение в правильном формате
            if img.mode not in ('RGB', 'RGBA', 'L'):
                img = img.convert('RGB')
            return img.filter(ImageFilter.EDGE_ENHANCE_MORE)
        except Exception as e:
            print(f"Ошибка в edge_filter: {e}")
            # Возвращаем оригинальное изображение при ошибке
            return img
    
    def emboss_filter(img):
        """Эффект рельефа"""
        return img.filter(ImageFilter.EMBOSS)
    
    def contour_filter(img):
        """Эффект тиснения/контура"""
        return img.filter(ImageFilter.CONTOUR)
    
    def smooth_filter(img):
        """Сглаживание изображения"""
        return img.filter(ImageFilter.SMOOTH_MORE)
    
    def vignette_filter(img):
        """Эффект виньетки (затемнение краев)"""
        from PIL import ImageDraw
        
        # Конвертируем в RGB для работы
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Создаем копию для затемнения
        width, height = img.size
        result = img.copy()
        pixels = result.load()
        
        # Параметры виньетки
        center_x, center_y = width // 2, height // 2
        max_dist = ((width/2)**2 + (height/2)**2) ** 0.5
        
        # Применяем затемнение к краям
        for y in range(height):
            for x in range(width):
                # Расстояние от центра
                dist = ((x - center_x) ** 2 + (y - center_y) ** 2) ** 0.5
                
                # Коэффициент затемнения (0.0 - полностью затемнено, 1.0 - без изменений)
                darken_factor = 1.0 - (dist / max_dist) ** 1.5 * 0.6
                darken_factor = max(0.3, darken_factor)  # Минимум 30% яркости
                
                r, g, b = pixels[x, y]
                pixels[x, y] = (
                    int(r * darken_factor),
                    int(g * darken_factor),
                    int(b * darken_factor)
                )
        
        return result
    
    def warm_tone_filter(img):
        """Теплый тон (желтоватый)"""
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Увеличиваем красный и желтый каналы
        from PIL import ImageEnhance
        enhancer = ImageEnhance.Color(img)
        enhanced = enhancer.enhance(1.2)
        
        # Применяем теплый оттенок
        width, height = enhanced.size
        pixels = enhanced.load()
        
        for py in range(height):
            for px in range(width):
                r, g, b = pixels[px, py]
                # Усиливаем красный и желтый
                r = min(255, int(r * 1.1))
                g = min(255, int(g * 1.05))
                b = min(255, int(b * 0.95))
                pixels[px, py] = (r, g, b)
        
        return enhanced
    
    def cool_tone_filter(img):
        """Холодный тон (синеватый)"""
        if img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Увеличиваем синий канал
        width, height = img.size
        pixels = img.load()
        
        for py in range(height):
            for px in range(width):
                r, g, b = pixels[px, py]
                # Усиливаем синий, уменьшаем красный
                r = min(255, int(r * 0.95))
                g = min(255, int(g * 0.98))
                b = min(255, int(b * 1.1))
                pixels[px, py] = (r, g, b)
        
        return img

    def reset_image(e):
        nonlocal current_image
        if original_image:
            current_image = original_image.copy()
            update_display(current_image)
            status_text.value = "Изображение сброшено"
            page.update()

    def save_image(e):
        if current_image:
            try:
                # В веб-режиме используем download
                # Сохраняем изображение во временный файл и скачиваем
                buf = io.BytesIO()
                # Определяем формат (по умолчанию PNG)
                format_type = 'PNG'
                file_ext = '.png'
                
                # Сохраняем в буфер
                if current_image.mode in ('RGBA', 'LA', 'P'):
                    # Для форматов с прозрачностью используем PNG
                    current_image.save(buf, format='PNG')
                else:
                    # Можно использовать JPEG для лучшего сжатия
                    rgb_image = current_image.convert('RGB')
                    rgb_image.save(buf, format='JPEG', quality=95)
                    format_type = 'JPEG'
                    file_ext = '.jpg'
                
                buf.seek(0)
                img_base64 = base64.b64encode(buf.getvalue()).decode()
                
                # Создаем ссылку для скачивания
                download_url = page.get_download_url(
                    f"edited_image{file_ext}",
                    buf.getvalue()
                )
                
                # Открываем ссылку для скачивания
                page.launch_url(download_url)
                status_text.value = f"Изображение сохранено как {format_type}"
                page.update()

            except Exception as ex:
                status_text.value = f"Ошибка сохранения: {ex}"
                page.update()

    # Создаем кнопки с улучшенным стилем
    def create_filter_button(text, filter_func, filter_name,
                             color=ft.colors.BLUE_600):
        return ft.Container(
            content=ft.ElevatedButton(
                text=text,
                on_click=lambda e: apply_filter(filter_func, filter_name),
                style=ft.ButtonStyle(
                    color=ft.colors.WHITE,
                    bgcolor=color,
                    padding=ft.padding.symmetric(
                        horizontal=15,  # Фиксированные значения для десктопа
                        vertical=10
                    ),
                    overlay_color=ft.colors.BLUE_400,
                ),
            ),
            margin=ft.margin.only(bottom=5)  # Фиксированное значение для десктопа
        )

    # FilePicker для открытия файлов (веб-режим)
    file_picker = ft.FilePicker(
        on_result=handle_file_pick,
        on_upload=handle_upload_complete
    )

    # Добавляем FilePicker в overlay
    page.overlay.append(file_picker)

    # Функция для обновления размеров при изменении размера экрана
    def update_layout():
        nonlocal image_container, filters_container
        img_w, img_h = get_image_size()
        cont_w, cont_h = get_image_container_size()
        filters_w = get_filters_width()
        
        # Обновляем размеры изображения
        if image_container.content:
            image_container.content.width = img_w
            image_container.content.height = img_h
        image_container.width = cont_w
        image_container.height = cont_h
        
        # Обновляем ширину контейнера фильтров
        filters_container.width = filters_w
        
        page.update()
    
    # Создаем контейнер для фильтров (вертикальный список слева)
    filters_container = ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(
                    "Фильтры",
                    size=24,  # Фиксированный размер для десктопа
                    weight=ft.FontWeight.BOLD,
                    color=ft.colors.WHITE
                ),
                create_filter_button(
                    "Ч/Б", bw_filter, "Черно-белый",
                    ft.colors.BLUE_GREY_700
                ),
                create_filter_button(
                    "Размытие", blur_filter, "Размытие",
                    ft.colors.GREY_700
                ),
                create_filter_button(
                    "Поворот", rotate_filter, "Поворот",
                    ft.colors.GREY_600
                ),
                create_filter_button(
                    "Контраст", contrast_filter, "Контраст",
                    ft.colors.GREY_800
                ),
                create_filter_button(
                    "Резкость", sharpness_filter, "Резкость",
                    ft.colors.GREY_500
                ),
                create_filter_button(
                    "Яркость", brightness_filter, "Яркость",
                    ft.colors.GREY_400
                ),
                create_filter_button(
                    "Насыщенность", saturation_filter, "Насыщенность",
                    ft.colors.PURPLE_600
                ),
                create_filter_button(
                    "Сепия", sepia_filter, "Сепия",
                    ft.colors.BROWN_600
                ),
                create_filter_button(
                    "Негатив", negative_filter, "Негатив",
                    ft.colors.DEEP_PURPLE_600
                ),
                create_filter_button(
                    "Край", edge_filter, "Эффект края",
                    ft.colors.INDIGO_600
                ),
                create_filter_button(
                    "Рельеф", emboss_filter, "Рельеф",
                    ft.colors.BLUE_GREY_600
                ),
                create_filter_button(
                    "Тиснение", contour_filter, "Тиснение",
                    ft.colors.TEAL_600
                ),
                create_filter_button(
                    "Сглаживание", smooth_filter, "Сглаживание",
                    ft.colors.CYAN_600
                ),
                create_filter_button(
                    "Теплый тон", warm_tone_filter, "Теплый тон",
                    ft.colors.ORANGE_600
                ),
                create_filter_button(
                    "Холодный тон", cool_tone_filter, "Холодный тон",
                    ft.colors.BLUE_600
                ),
                ft.Container(
                    content=ft.ElevatedButton(
                        "Сброс",
                        on_click=reset_image,
                        style=ft.ButtonStyle(
                            color=ft.colors.WHITE,
                            bgcolor=ft.colors.RED_600,
                            padding=ft.padding.symmetric(
                                horizontal=20, vertical=12
                            ),
                        ),
                    ),
                    margin=ft.margin.only(top=10)
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=8,
            scroll=ft.ScrollMode.AUTO
        ),
        visible=True,  # Делаем видимым сразу
        padding=20,  # Фиксированное значение для десктопа
        width=get_filters_width(),
        bgcolor=ft.colors.GREY_900,
        border_radius=15,
        shadow=ft.BoxShadow(
            spread_radius=1,
            blur_radius=10,
            color=ft.colors.BLACK54,
        ),
        margin=ft.margin.only(right=20, bottom=0)  # Фиксированные значения для десктопа
    )

    # Отдельный контейнер для кнопки сохранения
    save_container = ft.Container(
        content=ft.ElevatedButton(
            "💾 Сохранить изображение",
            on_click=save_image,
            style=ft.ButtonStyle(
                color=ft.colors.WHITE,
                bgcolor=ft.colors.GREEN_600,
                padding=ft.padding.symmetric(horizontal=30, vertical=15),
                overlay_color=ft.colors.GREEN_400,
            ),
        ),
        visible=False,
        margin=ft.margin.only(bottom=20)
    )

    # Кнопка выбора файла с улучшенным стилем
    open_button = ft.Container(
        content=ft.ElevatedButton(
            "📁 Выбрать изображение",
            on_click=lambda _: file_picker.pick_files(
                allow_multiple=False,
                allowed_extensions=['png', 'jpg', 'jpeg', 'bmp', 'gif'],
                dialog_title="Выберите изображение"
            ),
            style=ft.ButtonStyle(
                color=ft.colors.WHITE,
                bgcolor=ft.colors.BLUE_600,
                padding=ft.padding.symmetric(horizontal=30, vertical=15),
                overlay_color=ft.colors.BLUE_400,
            ),
        ),
        margin=ft.margin.only(bottom=10)
    )

    # Функция для обновления layout при изменении размера экрана
    def on_resize(e):
        # Обновляем размеры при изменении размера экрана
        if current_image:
            update_display(current_image)
        page.update()
    
    # Добавляем обработчик изменения размера экрана
    page.on_resize = on_resize
    
    # Собираем интерфейс - добавляем элементы напрямую на страницу
    print("DEBUG: Добавляем элементы на страницу")  # Отладочный вывод
    
    # Создаем Column с элементами
    main_column = ft.Column(
        [
            ft.Text(
                "🎨 Photo Editor",
                size=36,
                weight=ft.FontWeight.BOLD,
                color=ft.colors.WHITE
            ),
            ft.Text(
                "Редактируйте и сохраняйте ваши фотографии",
                size=16,
                color=ft.colors.WHITE70,
                text_align=ft.TextAlign.CENTER
            ),
            open_button,
            status_text,
            # Адаптивный layout: всегда используем Column для лучшей совместимости
            # На мобильных фильтры сверху, фото снизу
            # На десктопе тоже вертикально, но с большими размерами
            ft.Column(
                controls=[
                    filters_container,  # Фильтры сверху
                    image_container,   # Фото снизу
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
                scroll=ft.ScrollMode.AUTO  # Включаем прокрутку
            ),
            save_container
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=15,
        scroll=ft.ScrollMode.AUTO
    )
    
    # Добавляем Column в контейнер с фоном
    main_container = ft.Container(
        content=main_column,
        padding=40,
        bgcolor=ft.colors.GREY_400,
        width=None,  # Автоматическая ширина
        height=None  # Автоматическая высота
    )
    
    page.add(main_container)
    print("DEBUG: Элементы добавлены, обновляем страницу")  # Отладочный вывод
    
    # Обновляем страницу после добавления всех элементов
    page.update()
    print("DEBUG: Страница обновлена")  # Отладочный вывод


# Запуск в веб-режиме с доступом из других сетей
if __name__ == "__main__":
    port = 1234
    print("=" * 50)
    print("Запуск фоторедактора...")
    print("Приложение будет доступно по адресу:")
    print(f"  - Локально: http://localhost:{port}")
    print(f"  - Из сети: http://ВАШ_IP:{port}")
    print("=" * 50)
    ft.app(
        target=main,
        view=ft.AppView.WEB_BROWSER,
        port=port,
        host="0.0.0.0"  # Доступ из других сетей
    )
