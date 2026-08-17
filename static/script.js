document.addEventListener('DOMContentLoaded', () => {
    // 1. Автоматическое скрытие уведомлений (классы .error и .success)
    const notifications = document.querySelectorAll('.error, .success');

    notifications.forEach(notification => {
        setTimeout(() => {
            notification.style.opacity = '0';
            notification.style.transition = 'opacity 0.5s ease-out';

            setTimeout(() => {
                notification.style.display = 'none';
            }, 500);
        }, 5000); // Скрыть через 5 секунд
    });

    // 2. Визуальный эффект при отправке формы
    const forms = document.querySelectorAll('form');

    forms.forEach(form => {
        form.addEventListener('submit', function () {
            const submitBtn = this.querySelector('button[type="submit"]');
            if (submitBtn) {
                const originalText = submitBtn.innerText;
                submitBtn.innerText = 'Обработка...';
                submitBtn.disabled = true;

                // Возвращаем кнопку в исходное состояние через 2 секунды (имитация запроса)
                setTimeout(() => {
                    submitBtn.innerText = originalText;
                    submitBtn.disabled = false;
                }, 2000);
            }
        });
    });
});
