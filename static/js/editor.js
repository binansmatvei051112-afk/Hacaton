document.addEventListener('DOMContentLoaded', function() {
    let currentStep = 1;
    const totalSteps = 7;

    const form = document.getElementById('program-form');
    const stepsNav = document.getElementById('steps-nav');
    const tabs = document.querySelectorAll('.step-tab');
    const stepContents = document.querySelectorAll('.step-content');
    const btnPrev = document.getElementById('btn-prev');
    const btnNext = document.getElementById('btn-next');
    const btnSubmit = document.getElementById('btn-submit-program');
    const totalHoursInput = document.getElementById('total_hours');
    const targetHoursSpan = document.getElementById('target-hours');
    const themesBody = document.getElementById('themes-body');
    const addThemeBtn = document.getElementById('add-theme');
    const btnGenerateDays = document.getElementById('btn-generate-days');
    const totalDaysInput = document.getElementById('total_days');
    
    const matrixGrid = document.getElementById('calendar-grid');
    const matrixHead = document.getElementById('matrix-head');
    const matrixBody = document.getElementById('matrix-body');
    const matrixEmptyMsg = document.getElementById('matrix-empty-msg');

    const ageGroups = [
        { value: "1", text: "Младшие школьники (7-10 лет)" },
        { value: "2", text: "Подростки (11-14 лет)" },
        { value: "3", text: "Старшеклассники (15-17 лет)" },
        { value: "4", text: "Разновозрастная группа (7-17 лет)" }
    ];

    const normativeDocs = [
        "Федеральный закон «Об образовании в Российской Федерации» № 273-ФЗ",
        "Приказ Министерства просвещения РФ № 629 «Об утверждении Порядка организации и осуществления образовательной деятельности по дополнительным общеобразовательным программам»",
        "Постановление Главного государственного санитарного врача РФ от 28.09.2020 № 28 «Об утверждении санитарных правил СП 2.4.3648-20»",
        "Концепция развития дополнительного образования детей до 2030 года",
        "Локальные акты и регламенты оценивания Образовательного центра «Персей»"
    ];

    function initFormDefaults() {
        const ageSelect = document.getElementById('age_group_id');
        if (ageSelect) {
            ageSelect.innerHTML = ageGroups.map(g => `<option value="${g.value}">${g.text}</option>`).join('');
        }

        const docsContainer = document.getElementById('normative-docs-container');
        if (docsContainer) {
            docsContainer.innerHTML = normativeDocs.map((doc) => `
                <label class="flex items-start space-x-3 text-sm text-slate-600 cursor-pointer py-1">
                    <input type="checkbox" name="normative_docs" value="${doc}" class="rounded text-blue-600 focus:ring-blue-500 mt-0.5" checked>
                    <span>${doc}</span>
                </label>
            `).join('');
        }

        addThemeRow();
        updateTargetHours();
    }

    function showStep(stepNum) {
        if (stepNum < 1 || stepNum > totalSteps) return;
        currentStep = stepNum;

        stepContents.forEach(content => {
            content.classList.remove('active');
            if (content.id === `step-${stepNum}`) {
                content.classList.add('active');
            }
        });

        tabs.forEach((tab, idx) => {
            if ((idx + 1) === stepNum) {
                tab.className = "step-tab border-b-2 border-blue-600 text-blue-600 font-semibold px-1 pb-3 transition-colors text-left whitespace-nowrap";
            } else {
                tab.className = "step-tab border-b-2 border-transparent text-slate-500 px-1 pb-3 transition-colors text-left whitespace-nowrap hover:text-slate-700";
            }
        });

        btnPrev.disabled = (currentStep === 1);
        if (currentStep === totalSteps) {
            btnNext.classList.add('hidden');
            btnSubmit.classList.remove('hidden');
        } else {
            btnNext.classList.remove('hidden');
            btnSubmit.classList.add('hidden');
        }

        stepsNav.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }

    function validateStep(stepNum) {
        const currentStepEl = document.getElementById(`step-${stepNum}`);
        if (!currentStepEl) return true;

        const fieldsToValidate = currentStepEl.querySelectorAll('input[placeholder*="*"], input[required], textarea[placeholder*="*"], select[required]');
        let isValid = true;

        fieldsToValidate.forEach(field => {
            field.classList.remove('border-red-500');
            if (!field.value.trim()) {
                field.classList.add('border-red-500');
                isValid = false;
            }
        });

        if (!isValid) {
            alert('Пожалуйста, заполните все обязательные поля (отмеченные звёздочкой) на текущем шаге перед тем, как продолжить.');
        }
        return isValid;
    }

    btnNext.addEventListener('click', () => {
        if (validateStep(currentStep)) showStep(currentStep + 1);
    });

    btnPrev.addEventListener('click', () => {
        showStep(currentStep - 1);
    });

    tabs.forEach(tab => {
        tab.addEventListener('click', (e) => {
            const targetStep = parseInt(e.target.getAttribute('data-step'));
            if (targetStep < currentStep || validateStep(currentStep)) {
                showStep(targetStep);
            }
        });
    });

    form.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && (e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT')) {
            e.preventDefault();
        }
    });

    function updateTargetHours() {
        targetHoursSpan.textContent = totalHoursInput.value || 0;
        calculateHours();
    }

    totalHoursInput.addEventListener('input', updateTargetHours);

    function addThemeRow() {
        const rowId = 'row-' + Date.now() + '-' + Math.random().toString(36).substr(2, 4);
        const tr = document.createElement('tr');
        tr.id = rowId;
        tr.className = "border-b border-slate-100 hover:bg-slate-50/50 transition-colors";
        
        tr.innerHTML = `
            <td class="py-3 px-2">
                <select name="theme_type[]" class="row-type-select w-full border border-slate-200 rounded-lg p-1.5 focus:outline-none focus:border-blue-600 text-xs">
                    <option value="Тема">Тема</option>
                    <option value="Раздел">Раздел</option>
                </select>
            </td>
            <td class="py-3 px-2">
                <input type="text" name="theme_num[]" class="row-num-input w-full border border-slate-200 rounded-lg p-1.5 text-center focus:outline-none focus:border-blue-600 text-xs" placeholder="1.1">
            </td>
            <td class="py-3 px-2">
                <input type="text" name="theme_title[]" class="row-title-input w-full border border-slate-200 rounded-lg p-1.5 focus:outline-none focus:border-blue-600 text-xs" placeholder="Введите название...">
            </td>
            <td class="py-3 px-2">
                <input type="number" name="theme_theory[]" class="hour-input theory-input w-full border border-slate-200 rounded-lg p-1.5 text-center focus:outline-none focus:border-blue-600 text-xs" value="0" min="0">
            </td>
            <td class="py-3 px-2">
                <input type="number" name="theme_practice[]" class="hour-input practice-input w-full border border-slate-200 rounded-lg p-1.5 text-center focus:outline-none focus:border-blue-600 text-xs" value="0" min="0">
            </td>
            <td class="py-3 px-2">
                <input type="text" name="theme_control[]" class="w-full border border-slate-200 rounded-lg p-1.5 focus:outline-none focus:border-blue-600 text-xs" placeholder="Практическая работа, опрос...">
            </td>
            <td class="py-3 px-2 text-right">
                <button type="button" class="delete-theme-btn p-1.5 text-slate-400 hover:text-red-500 rounded-lg transition-colors">✕</button>
            </td>
        `;
        
        themesBody.appendChild(tr);
        calculateHours();
    }

    addThemeBtn.addEventListener('click', addThemeRow);

    themesBody.addEventListener('click', function(e) {
        if (e.target.closest('.delete-theme-btn')) {
            const row = e.target.closest('tr');
            if (themesBody.children.length > 1) {
                row.remove();
                calculateHours();
            } else {
                alert('Учебный план должен содержать как минимум одну строку.');
            }
        }
    });

    themesBody.addEventListener('input', function(e) {
        if (e.target.classList.contains('hour-input')) {
            if (parseInt(e.target.value) < 0 || isNaN(parseInt(e.target.value))) {
                e.target.value = 0;
            }
            calculateHours();
        }
    });

    function calculateHours() {
        let theorySum = 0;
        let practiceSum = 0;

        themesBody.querySelectorAll('.theory-input').forEach(input => theorySum += parseInt(input.value) || 0);
        themesBody.querySelectorAll('.practice-input').forEach(input => practiceSum += parseInt(input.value) || 0);

        const totalSum = theorySum + practiceSum;
        const targetHours = parseInt(totalHoursInput.value) || 0;

        document.getElementById('total-theory').textContent = theorySum;
        document.getElementById('total-practice').textContent = practiceSum;
        
        const totalSumSpan = document.getElementById('total-sum');
        totalSumSpan.textContent = totalSum;

        const warningEl = document.getElementById('hours-warning');
        if (totalSum !== targetHours) {
            totalSumSpan.className = "text-red-600 font-bold";
            warningEl.classList.remove('hidden');
        } else {
            totalSumSpan.className = "text-green-600 font-bold";
            warningEl.classList.add('hidden');
        }
    }

    if (btnGenerateDays) {
        btnGenerateDays.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();

            const totalDays = parseInt(totalDaysInput.value) || 0;
            if (totalDays <= 0) {
                alert('Введите количество дней (минимум 1).');
                return;
            }

            const themeRows = themesBody ? themesBody.querySelectorAll('tr') : [];
            if (themeRows.length === 0) {
                alert('Сначала заполните Учебно-тематический план на Шаге 4!');
                return;
            }

            let headHtml = `
                <tr>
                    <th class="p-3 border-r border-slate-200 min-w-[250px]">Наименование разделов и тем</th>
                    <th class="p-3 border-r border-slate-200 w-20 text-center">Всего часов</th>
            `;
            for (let d = 1; d <= totalDays; d++) {
                headHtml += `<th class="p-3 border-r border-slate-200 w-12 text-center bg-blue-50/50" title="День ${d}">${d}</th>`;
            }
            headHtml += `</tr>`;
            matrixHead.innerHTML = headHtml;

            let bodyHtml = '';
            let currentSectionId = 0;

            themeRows.forEach((row) => {
                const typeSelect = row.querySelector('.row-type-select');
                const numInput = row.querySelector('.row-num-input');
                const titleInput = row.querySelector('.row-title-input');
                
                const type = typeSelect ? typeSelect.value : 'Тема';
                const num = numInput ? numInput.value.trim() : '';
                const title = titleInput ? titleInput.value.trim() : 'Без названия';
                
                const theory = parseInt(row.querySelector('.theory-input')?.value) || 0;
                const practice = parseInt(row.querySelector('.practice-input')?.value) || 0;
                const totalHours = theory + practice;

                if (type === 'Раздел') {
                    currentSectionId++;
                    bodyHtml += `
                        <tr class="bg-slate-100 font-bold text-slate-800 section-row" data-section-id="${currentSectionId}">
                            <td class="p-3 border-r border-slate-200">
                                <input type="hidden" name="matrix_row_type[]" value="section">
                                <input type="hidden" name="matrix_row_title[]" value="${num}. ${title}">
                                ${num}. ${title}
                            </td>
                            <td class="p-3 border-r border-slate-200 text-center section-total-target">${totalHours}</td>
                    `;
                    for (let d = 1; d <= totalDays; d++) {
                        bodyHtml += `<td class="p-3 border-r border-slate-200 text-center text-blue-700 section-day-sum" data-day="${d}">0</td>`;
                    }
                    bodyHtml += `</tr>`;
                } else {
                    bodyHtml += `
                        <tr class="hover:bg-slate-50 transition-colors theme-row" data-parent-section="${currentSectionId}">
                            <td class="p-3 border-r border-slate-200 text-slate-600 pl-6">
                                <input type="hidden" name="matrix_row_type[]" value="theme">
                                <input type="hidden" name="matrix_row_title[]" value="${num}. ${title}">
                                ${num}. ${title}
                            </td>
                            <td class="p-3 border-r border-slate-200 text-center text-slate-500 theme-total-target">${totalHours}</td>
                    `;
                    for (let d = 1; d <= totalDays; d++) {
                        bodyHtml += `
                            <td class="p-1 border-r border-slate-200">
                                <input type="number" name="matrix_day_${d}[]" data-day="${d}" data-parent="${currentSectionId}" class="matrix-input w-full p-1 text-center text-sm border-none focus:ring-2 focus:ring-blue-500 bg-transparent rounded" value="" min="0" max="24">
                            </td>
                        `;
                    }
                    bodyHtml += `</tr>`;
                }
            });

            matrixBody.innerHTML = bodyHtml;
            matrixEmptyMsg.classList.add('hidden');
            matrixGrid.classList.remove('hidden');
        });

        matrixBody.addEventListener('input', function(e) {
            if (e.target.classList.contains('matrix-input')) {
                const day = e.target.getAttribute('data-day');
                const parentSectionId = e.target.getAttribute('data-parent');
                
                if (parentSectionId !== "0") {
                    const inputsForDayAndSection = matrixBody.querySelectorAll(`input.matrix-input[data-day="${day}"][data-parent="${parentSectionId}"]`);
                    let sum = 0;
                    inputsForDayAndSection.forEach(input => {
                        sum += parseInt(input.value) || 0;
                    });

                    const sectionRow = matrixBody.querySelector(`tr.section-row[data-section-id="${parentSectionId}"]`);
                    if (sectionRow) {
                        const sumCell = sectionRow.querySelector(`td.section-day-sum[data-day="${day}"]`);
                        if (sumCell) {
                            sumCell.textContent = sum > 0 ? sum : '0';
                        }
                    }
                }
            }
        });
    }

    form.addEventListener('submit', function(e) {
        e.preventDefault();

        const theorySum = parseInt(document.getElementById('total-theory').textContent) || 0;
        const practiceSum = parseInt(document.getElementById('total-practice').textContent) || 0;
        const targetHours = parseInt(totalHoursInput.value) || 0;

        if ((theorySum + practiceSum) !== targetHours) {
            alert('Ошибка генерации! Распределенные в таблице учебного плана часы не равны общему объему программы на Титульном листе. Пожалуйста, вернитесь на Шаг 4 и скорректируйте данные.');
            showStep(4);
            return;
        }

        if (matrixBody.children.length === 0) {
            alert('Пожалуйста, перейдите на Шаг 7 и нажмите кнопку «Построить сетку-матрицу» перед отправкой.');
            showStep(7);
            return;
        }

        btnSubmit.disabled = true;
        btnSubmit.textContent = "Формирование документа...";

        const formData = new FormData(form);

        fetch(window.location.pathname, {
            method: 'POST',
            body: formData
        })
        .then(response => {
            if (response.ok) {
                return response.blob();
            }
            throw new Error('Произошла внутренняя ошибка сервера при генерации .docx файла.');
        })
        .then(blob => {
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `Образовательная_программа_${document.getElementById('title').value || 'HackDoc'}.docx`;
            document.body.appendChild(a);
            a.click();
            a.remove();
        })
        .catch(error => {
            alert(error.message);
        })
        .finally(() => {
            btnSubmit.disabled = false;
            btnSubmit.textContent = "Сгенерировать программу (.docx)";
        });
    });

    initFormDefaults();
});