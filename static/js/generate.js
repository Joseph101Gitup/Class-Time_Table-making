/**
 * generate.js — Dynamically builds the teacher free-hour constraint matrix
 * and serializes it to the hidden form field on submit.
 */

(function () {
  const DAY_LABELS = window.DAY_LABELS || {};
  const TEACHERS = window.TEACHERS || [];
  const container = document.getElementById('matrix-container');
  const hiddenField = document.getElementById('id_free_hours_data');
  const periodsInput = document.getElementById('id_periods_per_day');

  if (!container || !TEACHERS.length) return;

  function getSelectedDays() {
    return Array.from(document.querySelectorAll('input.day-cb:checked')).map(cb => cb.value);
  }

  function getPeriods() {
    const val = parseInt(periodsInput ? periodsInput.value : 6, 10);
    return isNaN(val) || val < 1 ? 6 : Math.min(val, 12);
  }

  function renderMatrix() {
    const days = getSelectedDays();
    const periods = getPeriods();

    if (!days.length || !TEACHERS.length) {
      container.innerHTML = '<div style="color:var(--text-muted);font-size:13px;padding:12px;">Select at least one day to configure availability.</div>';
      return;
    }

    let html = '<table class="matrix-table"><thead><tr>';
    html += '<th style="text-align:left;min-width:140px">Teacher</th>';
    for (const day of days) {
      for (let p = 1; p <= periods; p++) {
        html += `<th>${(DAY_LABELS[day] || day).slice(0,3)}<br><span style="opacity:.7">P${p}</span></th>`;
      }
    }
    html += '</tr></thead><tbody>';

    for (const teacher of TEACHERS) {
      const freeHours = teacher.freeHours || {};
      html += `<tr><td>${teacher.name}</td>`;
      for (const day of days) {
        const dayFree = freeHours[day] || [];
        for (let p = 1; p <= periods; p++) {
          const checked = dayFree.includes(p) ? 'checked' : '';
          html += `<td><input type="checkbox" class="fh-cb" data-teacher="${teacher.id}" data-day="${day}" data-period="${p}" ${checked}></td>`;
        }
      }
      html += '</tr>';
    }

    html += '</tbody></table>';
    html += '<div style="font-size:11px;color:var(--text-muted);margin-top:8px;">☑ = Teacher is <strong>unavailable</strong> at that period.</div>';
    container.innerHTML = html;
  }

  function collectFreeHours() {
    const result = {};
    document.querySelectorAll('.fh-cb:checked').forEach(cb => {
      const tid = cb.dataset.teacher;
      const day = cb.dataset.day;
      const period = parseInt(cb.dataset.period, 10);
      if (!result[tid]) result[tid] = {};
      if (!result[tid][day]) result[tid][day] = [];
      result[tid][day].push(period);
    });
    return result;
  }

  // Initial render
  renderMatrix();

  // Re-render when days or periods change
  document.querySelectorAll('input.day-cb').forEach(cb => {
    cb.addEventListener('change', renderMatrix);
  });
  if (periodsInput) {
    periodsInput.addEventListener('input', renderMatrix);
  }

  // Serialize on submit
  const form = document.getElementById('generate-form');
  if (form) {
    form.addEventListener('submit', function () {
      if (hiddenField) {
        hiddenField.value = JSON.stringify(collectFreeHours());
      }

      // Show loading state
      const btn = document.getElementById('generate-btn');
      if (btn) {
        btn.disabled = true;
        btn.innerHTML = '⏳ Generating…';
      }
    });
  }
})();
