/**
 * Netflix Global Catalog Intelligence Platform - Client Side JavaScript
 */

let currentPage = 1;
let currentViewMode = 'grid'; // 'grid' | 'table'
let searchDebounceTimeout = null;

document.addEventListener('DOMContentLoaded', () => {
    const galeria = document.getElementById('galeria');
    const formCharts = document.getElementById('form-charts');
    const btnReset = document.getElementById('btn-reset-filters');
    const filterType = document.getElementById('filter-type');
    const filterPais = document.getElementById('filter-pais');
    const filterMinYear = document.getElementById('filter-min-year');
    const filterMaxYear = document.getElementById('filter-max-year');

    // Inicialización del menú hamburguesa responsive
    setupMobileMenu();

    // Manejador de navegación pegajosa (Sticky Nav) con resaltado de sección
    setupStickyNav();

    // Inicializar explorador dinámico de títulos y pickers
    setupTitleSearch();

    // Eventos de selección de tarjetas de gráficas
    if (formCharts) {
        formCharts.querySelectorAll('input[name="charts"]').forEach(chk => {
            chk.addEventListener('change', () => actualizarTarjeta(chk));
        });

        document.querySelectorAll('input[name="charts"]:checked')
            .forEach(chk => chk.closest('.card')?.classList.add('sel'));

        refrescarBoton();

        formCharts.addEventListener('submit', async (e) => {
            e.preventDefault();
            const btn = document.getElementById('btn-generar');
            if (!btn || btn.disabled) return;

            btn.disabled = true;
            btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Generando gráficas...';

            const seleccionadas = [...document.querySelectorAll('input[name="charts"]:checked')];
            if (galeria) galeria.innerHTML = '';

            await Promise.allSettled(seleccionadas.map(generarUna));
            await cargarAnalitica();

            btn.innerHTML = '<i class="fa-solid fa-wand-magic-sparkles"></i> Generar gráficas';
            refrescarBoton();
        });
    }

    // Botón para resetear filtros
    if (btnReset) {
        btnReset.addEventListener('click', () => {
            if (filterType) filterType.value = '';
            if (filterPais) filterPais.value = '';
            if (filterMinYear) filterMinYear.value = '';
            if (filterMaxYear) filterMaxYear.value = '';

            const pickerYear = document.getElementById('picker-exact-year');
            const pickerGenre = document.getElementById('picker-genre');
            const pickerType = document.getElementById('picker-type');
            const pickerCountry = document.getElementById('picker-country');
            const searchInput = document.getElementById('search-title-input');

            if (pickerYear) pickerYear.value = '';
            if (pickerGenre) pickerGenre.value = '';
            if (pickerType) pickerType.value = '';
            if (pickerCountry) pickerCountry.value = '';
            if (searchInput) searchInput.value = '';

            currentPage = 1;
            cargarAnalitica();
            cargarTitulos(1);
        });
    }

    // Escuchar cambios en los filtros globales
    [filterType, filterPais, filterMinYear, filterMaxYear].forEach(el => {
        if (el) {
            el.addEventListener('change', () => {
                currentPage = 1;
                cargarAnalitica();
                cargarTitulos(1);
            });
        }
    });

    // Cargar métricas e inicio del explorador de títulos
    cargarAnalitica();
    cargarTitulos(1);
});

function setupMobileMenu() {
    const menuToggle = document.getElementById('menu-toggle');
    const navLinks = document.getElementById('nav-links');

    if (menuToggle && navLinks) {
        menuToggle.addEventListener('click', (e) => {
            e.stopPropagation();
            navLinks.classList.toggle('open');
            const isOpen = navLinks.classList.contains('open');
            menuToggle.innerHTML = isOpen
                ? '<i class="fa-solid fa-xmark"></i>'
                : '<i class="fa-solid fa-bars"></i>';
        });

        navLinks.querySelectorAll('.nav-item').forEach(link => {
            link.addEventListener('click', () => {
                if (window.innerWidth <= 992) {
                    navLinks.classList.remove('open');
                    menuToggle.innerHTML = '<i class="fa-solid fa-bars"></i>';
                }
            });
        });

        document.addEventListener('click', (e) => {
            if (window.innerWidth <= 992 && navLinks.classList.contains('open')) {
                if (!navLinks.contains(e.target) && !menuToggle.contains(e.target)) {
                    navLinks.classList.remove('open');
                    menuToggle.innerHTML = '<i class="fa-solid fa-bars"></i>';
                }
            }
        });
    }
}

function setupStickyNav() {
    const navItems = document.querySelectorAll('.sticky-nav .nav-item');
    const sections = document.querySelectorAll('.content-section');

    window.addEventListener('scroll', () => {
        let current = '';
        sections.forEach(section => {
            const sectionTop = section.offsetTop - 140;
            if (window.scrollY >= sectionTop) {
                current = section.getAttribute('id');
            }
        });

        navItems.forEach(item => {
            item.classList.remove('active');
            if (item.getAttribute('href') === '#' + current) {
                item.classList.add('active');
            }
        });
    });
}

function setupTitleSearch() {
    const pickerYear = document.getElementById('picker-exact-year');
    const pickerGenre = document.getElementById('picker-genre');
    const pickerType = document.getElementById('picker-type');
    const pickerCountry = document.getElementById('picker-country');
    const searchInput = document.getElementById('search-title-input');
    const btnClear = document.getElementById('btn-clear-search');
    const btnPrev = document.getElementById('btn-prev-page');
    const btnNext = document.getElementById('btn-next-page');
    const btnViewGrid = document.getElementById('btn-view-grid');
    const btnViewTable = document.getElementById('btn-view-table');

    // Escuchar cambios en los selectores del explorador
    [pickerYear, pickerGenre, pickerType, pickerCountry].forEach(picker => {
        if (picker) {
            picker.addEventListener('change', () => {
                currentPage = 1;
                cargarTitulos(1);
            });
        }
    });

    if (searchInput) {
        searchInput.addEventListener('input', () => {
            if (btnClear) {
                btnClear.style.display = searchInput.value.trim() ? 'block' : 'none';
            }

            clearTimeout(searchDebounceTimeout);
            searchDebounceTimeout = setTimeout(() => {
                currentPage = 1;
                cargarTitulos(1);
            }, 350);
        });
    }

    if (btnClear) {
        btnClear.addEventListener('click', () => {
            if (searchInput) searchInput.value = '';
            btnClear.style.display = 'none';
            currentPage = 1;
            cargarTitulos(1);
        });
    }

    if (btnPrev) {
        btnPrev.addEventListener('click', () => {
            if (currentPage > 1) {
                cargarTitulos(currentPage - 1);
            }
        });
    }

    if (btnNext) {
        btnNext.addEventListener('click', () => {
            cargarTitulos(currentPage + 1);
        });
    }

    // Alternar modos de vista (Grid vs Tabla)
    if (btnViewGrid && btnViewTable) {
        btnViewGrid.addEventListener('click', () => {
            currentViewMode = 'grid';
            btnViewGrid.classList.add('active');
            btnViewTable.classList.remove('active');
            cargarTitulos(currentPage);
        });

        btnViewTable.addEventListener('click', () => {
            currentViewMode = 'table';
            btnViewTable.classList.add('active');
            btnViewGrid.classList.remove('active');
            cargarTitulos(currentPage);
        });
    }
}

async function cargarTitulos(page = 1) {
    const displayWrapper = document.getElementById('titles-display-container');
    const countEl = document.getElementById('search-results-count');
    const pageInd = document.getElementById('search-page-indicator');
    const paginationBox = document.getElementById('search-pagination');
    const btnPrev = document.getElementById('btn-prev-page');
    const btnNext = document.getElementById('btn-next-page');
    const pagesText = document.getElementById('pagination-pages-text');
    const searchInput = document.getElementById('search-title-input');

    const pickerYear = document.getElementById('picker-exact-year')?.value || '';
    const pickerGenre = document.getElementById('picker-genre')?.value || '';
    const pickerType = document.getElementById('picker-type')?.value || '';
    const pickerCountry = document.getElementById('picker-country')?.value || '';

    if (!displayWrapper) return;

    displayWrapper.innerHTML = `
        <div class="title-skeleton-loading">
            <i class="fa-solid fa-spinner fa-spin text-red"></i> Cargando listado de títulos...
        </div>
    `;

    const filtros = obtenerFiltrosGlobales();
    const queryParams = new URLSearchParams();

    // Priorizar los selectores del explorador si están seleccionados
    if (pickerYear) queryParams.append('exact_year', pickerYear);
    if (pickerGenre) queryParams.append('genre', pickerGenre);
    if (pickerType) queryParams.append('type', pickerType);
    else if (filtros.type) queryParams.append('type', filtros.type);

    if (pickerCountry) queryParams.append('pais', pickerCountry);
    else if (filtros.pais) queryParams.append('pais', filtros.pais);

    if (filtros.min_year && !pickerYear) queryParams.append('min_year', filtros.min_year);
    if (filtros.max_year && !pickerYear) queryParams.append('max_year', filtros.max_year);

    if (searchInput && searchInput.value.trim()) {
        queryParams.append('q', searchInput.value.trim());
    }

    queryParams.append('page', page);
    queryParams.append('limit', currentViewMode === 'table' ? 15 : 12);

    try {
        const resp = await fetch('/api/titulos?' + queryParams.toString());
        const data = await resp.json();

        if (!resp.ok) {
            displayWrapper.innerHTML = `<div class="title-skeleton-loading"><i class="fa-solid fa-exclamation"></i> Error al cargar el listado.</div>`;
            return;
        }

        currentPage = data.page;

        if (countEl) {
            countEl.innerHTML = `Mostrando listado de <strong>${data.total.toLocaleString()}</strong> producciones`;
        }
        if (pageInd) {
            pageInd.textContent = `Página ${data.page} de ${data.pages}`;
        }

        if (!data.items || data.items.length === 0) {
            displayWrapper.innerHTML = `
                <div class="title-skeleton-loading">
                    <i class="fa-solid fa-folder-open"></i> No se encontraron títulos para la combinación seleccionada.
                </div>
            `;
            if (paginationBox) paginationBox.style.display = 'none';
            return;
        }

        if (currentViewMode === 'table') {
            // Renderizar Vista en Tabla
            displayWrapper.innerHTML = `
                <div class="titles-table-wrapper">
                    <table class="titles-table">
                        <thead>
                            <tr>
                                <th>Título</th>
                                <th>Tipo</th>
                                <th>Año</th>
                                <th>Duración</th>
                                <th>Rating</th>
                                <th>País</th>
                                <th>Géneros</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${data.items.map(item => `
                                <tr>
                                    <td><strong>${item.title}</strong></td>
                                    <td><span class="title-type-badge ${item.type === 'Movie' ? 'movie' : 'tv-show'}">${item.type}</span></td>
                                    <td>${item.release_year}</td>
                                    <td>${item.duration || '-'}</td>
                                    <td>${item.rating ? `<span class="meta-rating">${item.rating}</span>` : '-'}</td>
                                    <td>${Array.isArray(item.country) ? item.country.join(', ') : item.country || '-'}</td>
                                    <td>${Array.isArray(item.listed_in) ? item.listed_in.slice(0, 2).join(', ') : '-'}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `;
        } else {
            // Renderizar Vista en Tarjetas Grid
            displayWrapper.innerHTML = `
                <div class="titles-grid">
                    ${data.items.map(item => {
                        const isMovie = item.type === 'Movie';
                        const badgeClass = isMovie ? 'movie' : 'tv-show';
                        const icon = isMovie ? 'fa-video' : 'fa-tv';
                        const countries = Array.isArray(item.country) ? item.country.join(', ') : (item.country || '');
                        const listedIn = Array.isArray(item.listed_in) ? item.listed_in : [];
                        const genreTags = listedIn.map(g => `<span class="genre-tag">${g}</span>`).join('');

                        return `
                            <div class="title-card">
                                <div>
                                    <div class="title-card-header">
                                        <h4 class="title-card-name">${item.title}</h4>
                                        <span class="title-type-badge ${badgeClass}">
                                            <i class="fa-solid ${icon}"></i> ${item.type}
                                        </span>
                                    </div>

                                    <div class="title-card-meta">
                                        <span><i class="fa-solid fa-calendar"></i> ${item.release_year}</span>
                                        ${item.rating ? `<span class="meta-rating">${item.rating}</span>` : ''}
                                        ${item.duration ? `<span><i class="fa-solid fa-clock"></i> ${item.duration}</span>` : ''}
                                        ${countries ? `<span><i class="fa-solid fa-location-dot"></i> ${countries}</span>` : ''}
                                    </div>

                                    <p class="title-card-desc">${item.description || 'Sin descripción disponible.'}</p>
                                </div>

                                <div class="title-card-genres">
                                    ${genreTags}
                                </div>
                            </div>
                        `;
                    }).join('')}
                </div>
            `;
        }

        // Actualizar estado de botones de paginación
        if (paginationBox) {
            paginationBox.style.display = data.pages > 1 ? 'flex' : 'none';
        }
        if (btnPrev) btnPrev.disabled = data.page <= 1;
        if (btnNext) btnNext.disabled = data.page >= data.pages;
        if (pagesText) pagesText.textContent = `Página ${data.page} de ${data.pages}`;

    } catch (err) {
        displayWrapper.innerHTML = `<div class="title-skeleton-loading"><i class="fa-solid fa-triangle-exclamation"></i> Error de conexión al servidor.</div>`;
    }
}

function obtenerFiltrosGlobales() {
    return {
        type: document.getElementById('filter-type')?.value || '',
        pais: document.getElementById('filter-pais')?.value || '',
        min_year: document.getElementById('filter-min-year')?.value || '',
        max_year: document.getElementById('filter-max-year')?.value || '',
    };
}

function construirQueryString(filtros) {
    const params = new URLSearchParams();
    Object.entries(filtros).forEach(([k, v]) => {
        if (v !== '' && v !== null && v !== undefined) {
            params.append(k, v);
        }
    });
    const str = params.toString();
    return str ? '?' + str : '';
}

function actualizarTarjeta(chk) {
    const card = chk.closest('.card');
    if (card) {
        card.classList.toggle('sel', chk.checked);
    }
    refrescarBoton();
}

function refrescarBoton() {
    const n = document.querySelectorAll('input[name="charts"]:checked').length;
    const btn = document.getElementById('btn-generar');
    const contador = document.getElementById('contador');

    if (btn) {
        btn.disabled = n === 0;
    }
    if (contador) {
        contador.textContent = `${n} ${n === 1 ? 'seleccionada' : 'seleccionadas'}`;
    }
}

function paramsDe(card) {
    const params = {};
    card.querySelectorAll('.params-box input').forEach(inp => {
        const parts = inp.name.split('__');
        const key = parts.length > 1 ? parts[1] : inp.name;
        params[key] = inp.value;
    });
    return params;
}

function agregarFigura(data) {
    const galeria = document.getElementById('galeria');
    if (!galeria) return;

    const emptyMsg = galeria.querySelector('.empty');
    if (emptyMsg) emptyMsg.remove();

    const fig = document.createElement('figure');
    const caption = document.createElement('figcaption');
    const detalle = Object.entries(data.params || {})
        .map(([k, v]) => `${k}: ${v}`).join('; ');

    caption.innerHTML = `
        <div>
            ${data.titulo}
            <small>${detalle}</small>
        </div>
    `;

    const img = new Image();
    img.src = '/' + data.imagen + '?v=' + Date.now();
    img.alt = data.titulo;

    fig.append(caption, img);
    galeria.prepend(fig);
}

function agregarError(mensaje) {
    const galeria = document.getElementById('galeria');
    if (!galeria) return;

    const p = document.createElement('p');
    p.className = 'error';
    p.innerHTML = `<i class="fa-solid fa-triangle-exclamation"></i> ${mensaje}`;
    galeria.prepend(p);
}

async function generarUna(chk) {
    const card = chk.closest('.card');
    if (!card) return;

    card.classList.add('loading');
    let spinner = card.querySelector('[data-spinner]');
    if (!spinner) {
        card.querySelector('label')?.insertAdjacentHTML(
            'beforeend', '<span class="spinner" data-spinner></span>'
        );
    }

    try {
        const filtros = obtenerFiltrosGlobales();
        const resp = await fetch('/api/grafica', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                chart: chk.value,
                params: paramsDe(card),
                filtros: filtros,
            }),
        });
        const data = await resp.json();
        if (resp.ok) {
            agregarFigura(data);
        } else {
            agregarError(data.error || 'Error al generar gráfica');
        }
    } catch (err) {
        agregarError('Error de conexión: ' + err.message);
    } finally {
        card.classList.remove('loading');
        card.querySelector('[data-spinner]')?.remove();
    }
}

async function cargarAnalitica() {
    const filtros = obtenerFiltrosGlobales();
    const query = construirQueryString(filtros);

    // 1. Resumen KPIs
    try {
        const r1 = await (await fetch('/api/analitica/resumen' + query)).json();
        const el = document.getElementById('resumen-content');
        if (el) {
            el.innerHTML = `
                <ul>
                    <li><strong>Total títulos:</strong> <span>${r1.total_titles ?? 0}</span></li>
                    <li><strong>Películas:</strong> <span>${r1.total_movies ?? 0}</span></li>
                    <li><strong>Series de TV:</strong> <span>${r1.total_tv_shows ?? 0}</span></li>
                </ul>
            `;
        }
    } catch (err) {
        const el = document.getElementById('resumen-content');
        if (el) el.textContent = 'Error al cargar resumen';
    }

    // 2. Países
    try {
        const r2 = await (await fetch('/api/analitica/paises' + query)).json();
        const el = document.getElementById('paises-content');
        if (el) {
            const items = (r2.items || []).slice(0, 6);
            const paisList = items.map(p => `
                <li>
                    <span><i class="fa-solid fa-location-dot text-red"></i> ${p.name}</span>
                    <strong>${p.count} títulos</strong>
                </li>
            `).join('');
            el.innerHTML = `<ul>${paisList}</ul>`;
        }
    } catch (err) {
        const el = document.getElementById('paises-content');
        if (el) el.textContent = 'Error al cargar países';
    }

    // 3. Géneros
    try {
        const r3 = await (await fetch('/api/analitica/generos' + query)).json();
        const el = document.getElementById('generos-content');
        if (el) {
            const items = (r3.items || []).slice(0, 6);
            const genList = items.map(g => `
                <li>
                    <span><i class="fa-solid fa-film text-red"></i> ${g.name}</span>
                    <strong>${g.count}</strong>
                </li>
            `).join('');
            el.innerHTML = `<ul>${genList}</ul>`;
        }
    } catch (err) {
        const el = document.getElementById('generos-content');
        if (el) el.textContent = 'Error al cargar géneros';
    }

    // 4. Tendencia
    try {
        const r4 = await (await fetch('/api/analitica/tendencia' + query)).json();
        const el = document.getElementById('tendencia-content');
        if (el) {
            const items = r4.items || [];
            const count = items.length;
            const recent = items.slice(-3).map(y => `<li>Año ${y.year}: <strong>${y.count} estrenos</strong></li>`).join('');
            el.innerHTML = `
                <p style="margin-bottom: 0.5rem;">${count} años de registros incluidos.</p>
                <ul>${recent}</ul>
            `;
        }
    } catch (err) {
        const el = document.getElementById('tendencia-content');
        if (el) el.textContent = 'Error al cargar tendencia';
    }

    // 5. Ratings
    try {
        const r5 = await (await fetch('/api/analitica/ratings' + query)).json();
        const el = document.getElementById('ratings-content');
        if (el) {
            const ratList = Object.entries(r5.items || {}).slice(0, 5)
                .map(([r, c]) => `
                    <li>
                        <strong>${r}:</strong>
                        <span>${c.Movie} Películas / ${c['TV Show']} Series</span>
                    </li>
                `).join('');
            el.innerHTML = `<ul>${ratList}</ul>`;
        }
    } catch (err) {
        const el = document.getElementById('ratings-content');
        if (el) el.textContent = 'Error al cargar ratings';
    }
}
