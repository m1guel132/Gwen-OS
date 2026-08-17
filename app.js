// ===== PDF.js Setup =====
pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';

// ===== State =====
var state = {
    pdf: null,
    currentPage: 1,
    totalPages: 0,
    scale: 1.5,
    baseScale: 1.5,
    rotation: 0,
    sidebarOpen: true,
    searchOpen: false,
    rendering: {},
    textContents: [],
    searchMatches: [],
    currentMatch: -1,
    fileName: '',
};

// ===== DOM References =====
function $(id) { return document.getElementById(id); }

var dom = {
    welcomeScreen: $('welcomeScreen'),
    app: $('app'),
    dropOverlay: $('dropOverlay'),
    fileInput: $('fileInput'),
    sidebar: $('sidebar'),
    thumbnailContainer: $('thumbnailContainer'),
    toolbar: $('toolbar'),
    viewerContainer: $('viewerContainer'),
    pdfViewer: $('pdfViewer'),
    loadingOverlay: $('loadingOverlay'),
    loadingText: $('loadingText'),
    pageInput: $('pageInput'),
    totalPages: $('totalPages'),
    zoomLevel: $('zoomLevel'),
    docTitle: $('docTitle'),
    searchBar: $('searchBar'),
    searchInput: $('searchInput'),
    searchResults: $('searchResults'),
    toastContainer: $('toastContainer'),
};

// ===== Toast Notifications =====
function showToast(message, type, duration) {
    type = type || 'info';
    duration = duration || 3000;
    var toast = document.createElement('div');
    toast.className = 'toast ' + type;
    toast.textContent = message;
    dom.toastContainer.appendChild(toast);

    setTimeout(function() {
        toast.classList.add('fade-out');
        setTimeout(function() { toast.remove(); }, 300);
    }, duration);
}

// ===== File Handling =====
function setupFileHandlers() {
    dom.fileInput.addEventListener('change', function(e) {
        var file = e.target.files[0];
        if (file) loadPDFFile(file);
        e.target.value = '';
    });

    var dragCounter = 0;

    document.addEventListener('dragenter', function(e) {
        e.preventDefault();
        dragCounter++;
        dom.dropOverlay.classList.add('active');
    });

    document.addEventListener('dragleave', function(e) {
        e.preventDefault();
        dragCounter--;
        if (dragCounter <= 0) {
            dragCounter = 0;
            dom.dropOverlay.classList.remove('active');
        }
    });

    document.addEventListener('dragover', function(e) {
        e.preventDefault();
    });

    document.addEventListener('drop', function(e) {
        e.preventDefault();
        dragCounter = 0;
        dom.dropOverlay.classList.remove('active');

        var files = e.dataTransfer.files;
        if (files.length > 0) {
            var file = files[0];
            if (file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf')) {
                loadPDFFile(file);
            } else {
                showToast('Por favor, selecciona un archivo PDF válido.', 'error');
            }
        }
    });

    $('btnNewFile').addEventListener('click', function() { dom.fileInput.click(); });
}

function loadPDFFile(file) {
    state.fileName = file.name.replace('.pdf', '');
    dom.docTitle.textContent = state.fileName;
    dom.docTitle.title = file.name;

    showLoading('Cargando documento...');
    showApp();

    var reader = new FileReader();
    reader.onload = function(e) {
        var typedArray = new Uint8Array(e.target.result);
        
        pdfjsLib.getDocument({ data: typedArray }).promise.then(function(pdf) {
            state.pdf = pdf;
            state.totalPages = pdf.numPages;
            state.currentPage = 1;
            state.rotation = 0;
            state.textContents = new Array(pdf.numPages).fill(null);
            state.searchMatches = [];
            state.currentMatch = -1;

            dom.totalPages.textContent = state.totalPages;
            dom.pageInput.max = state.totalPages;
            dom.pageInput.value = 1;

            fitToWidth().then(function() {
                return renderAllPages();
            }).then(function() {
                return renderThumbnails();
            }).then(function() {
                hideLoading();
                showToast('"' + state.fileName + '" cargado — ' + state.totalPages + ' páginas', 'success');
            });
        }).catch(function(error) {
            console.error('Error loading PDF:', error);
            hideLoading();
            showToast('Error al cargar el PDF. Verifica que el archivo no esté dañado.', 'error');
        });
    };
    reader.readAsArrayBuffer(file);
}

// ===== UI State =====
function showApp() {
    dom.welcomeScreen.classList.add('hidden');
    dom.app.classList.remove('hidden');
}

function showLoading(text) {
    dom.loadingText.textContent = text;
    dom.loadingOverlay.classList.remove('hidden');
}

function hideLoading() {
    dom.loadingOverlay.classList.add('hidden');
}

// ===== Rendering =====
function fitToWidth() {
    if (!state.pdf) return Promise.resolve();
    return state.pdf.getPage(1).then(function(page) {
        var viewport = page.getViewport({ scale: 1, rotation: state.rotation });
        var containerWidth = dom.viewerContainer.clientWidth - 60;
        state.scale = containerWidth / viewport.width;
        state.baseScale = state.scale;
        updateZoomDisplay();
    });
}

function renderPage(pageNum, container) {
    if (state.rendering[pageNum]) return Promise.resolve();
    state.rendering[pageNum] = true;

    return state.pdf.getPage(pageNum).then(function(page) {
        var viewport = page.getViewport({ scale: state.scale, rotation: state.rotation });

        var wrapper = document.createElement('div');
        wrapper.className = 'page-wrapper';
        wrapper.id = 'page-' + pageNum;
        wrapper.style.width = viewport.width + 'px';
        wrapper.style.height = viewport.height + 'px';

        var canvas = document.createElement('canvas');
        var context = canvas.getContext('2d');
        var dpr = window.devicePixelRatio || 1;
        canvas.width = viewport.width * dpr;
        canvas.height = viewport.height * dpr;
        canvas.style.width = viewport.width + 'px';
        canvas.style.height = viewport.height + 'px';
        context.scale(dpr, dpr);

        wrapper.appendChild(canvas);

        var textLayerDiv = document.createElement('div');
        textLayerDiv.className = 'text-layer';
        wrapper.appendChild(textLayerDiv);

        var label = document.createElement('div');
        label.className = 'page-number-label';
        label.textContent = 'Página ' + pageNum;

        container.appendChild(wrapper);
        container.appendChild(label);

        return page.render({ canvasContext: context, viewport: viewport }).promise.then(function() {
            return page.getTextContent();
        }).then(function(textContent) {
            state.textContents[pageNum - 1] = textContent;

            var textItems = textContent.items;
            for (var i = 0; i < textItems.length; i++) {
                var item = textItems[i];
                var span = document.createElement('span');
                var tx = pdfjsLib.Util.transform(viewport.transform, item.transform);
                span.style.left = tx[4] + 'px';
                span.style.top = tx[5] + 'px';
                span.style.fontSize = Math.hypot(tx[0], tx[1]) + 'px';
                span.style.fontFamily = item.fontName || 'sans-serif';

                if (tx[0] !== 0) {
                    var angle = Math.atan2(tx[1], tx[0]);
                    if (angle !== 0) {
                        span.style.transform = 'rotate(' + angle + 'rad)';
                    }
                }

                span.textContent = item.str;
                span.setAttribute('data-page-num', pageNum);
                textLayerDiv.appendChild(span);
            }
        });
    }).catch(function(err) {
        console.error('Error rendering page ' + pageNum + ':', err);
    }).finally(function() {
        delete state.rendering[pageNum];
    });
}

function renderAllPages() {
    dom.pdfViewer.innerHTML = '';
    state.rendering = {};

    var chain = Promise.resolve();
    for (var i = 1; i <= state.totalPages; i++) {
        (function(pageNum) {
            chain = chain.then(function() {
                return renderPage(pageNum, dom.pdfViewer);
            });
        })(i);
    }
    return chain;
}

function renderThumbnails() {
    dom.thumbnailContainer.innerHTML = '';
    if (!state.pdf) return Promise.resolve();

    var chain = Promise.resolve();
    for (var i = 1; i <= state.totalPages; i++) {
        (function(pageNum) {
            chain = chain.then(function() {
                return state.pdf.getPage(pageNum).then(function(page) {
                    var viewport = page.getViewport({ scale: 0.3, rotation: state.rotation });

                    var item = document.createElement('div');
                    item.className = 'thumbnail-item' + (pageNum === state.currentPage ? ' active' : '');
                    item.setAttribute('data-page', pageNum);

                    var canvas = document.createElement('canvas');
                    var context = canvas.getContext('2d');
                    canvas.width = viewport.width;
                    canvas.height = viewport.height;

                    var num = document.createElement('div');
                    num.className = 'thumbnail-page-number';
                    num.textContent = pageNum;

                    item.appendChild(canvas);
                    item.appendChild(num);
                    dom.thumbnailContainer.appendChild(item);

                    item.addEventListener('click', function() { goToPage(pageNum); });

                    return page.render({ canvasContext: context, viewport: viewport }).promise;
                });
            });
        })(i);
    }
    return chain;
}

// ===== Navigation =====
function goToPage(pageNum) {
    pageNum = Math.max(1, Math.min(pageNum, state.totalPages));
    state.currentPage = pageNum;
    dom.pageInput.value = pageNum;

    var pageEl = document.getElementById('page-' + pageNum);
    if (pageEl) {
        pageEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    updateActiveThumbnail();
}

function updateActiveThumbnail() {
    var items = document.querySelectorAll('.thumbnail-item');
    for (var i = 0; i < items.length; i++) {
        var el = items[i];
        if (parseInt(el.getAttribute('data-page')) === state.currentPage) {
            el.classList.add('active');
        } else {
            el.classList.remove('active');
        }
    }
}

function nextPage() {
    if (state.currentPage < state.totalPages) {
        goToPage(state.currentPage + 1);
    }
}

function prevPage() {
    if (state.currentPage > 1) {
        goToPage(state.currentPage - 1);
    }
}

function setupScrollTracking() {
    dom.viewerContainer.addEventListener('scroll', function() {
        var pages = document.querySelectorAll('.page-wrapper');
        var containerRect = dom.viewerContainer.getBoundingClientRect();
        var containerCenter = containerRect.top + containerRect.height / 2;

        var closestPage = 1;
        var closestDist = Infinity;

        for (var i = 0; i < pages.length; i++) {
            var page = pages[i];
            var rect = page.getBoundingClientRect();
            var pageCenter = rect.top + rect.height / 2;
            var dist = Math.abs(pageCenter - containerCenter);
            if (dist < closestDist) {
                closestDist = dist;
                closestPage = parseInt(page.id.replace('page-', ''));
            }
        }

        if (closestPage !== state.currentPage) {
            state.currentPage = closestPage;
            dom.pageInput.value = closestPage;
            updateActiveThumbnail();
        }
    });
}

// ===== Zoom =====
function updateZoomDisplay() {
    var percent = Math.round((state.scale / state.baseScale) * 100);
    dom.zoomLevel.textContent = percent + '%';
}

function setZoom(newScale) {
    state.scale = Math.max(0.3, Math.min(5, newScale));
    updateZoomDisplay();

    var currentPageNum = state.currentPage;
    renderAllPages().then(function() {
        if (state.searchOpen && state.searchMatches.length > 0) {
            highlightSearchMatches();
        }
        goToPage(currentPageNum);
    });
}

function zoomIn() {
    setZoom(state.scale * 1.2);
}

function zoomOut() {
    setZoom(state.scale / 1.2);
}

function zoomFitWidth() {
    fitToWidth().then(function() {
        var currentPageNum = state.currentPage;
        renderAllPages().then(function() {
            if (state.searchOpen && state.searchMatches.length > 0) {
                highlightSearchMatches();
            }
            goToPage(currentPageNum);
        });
    });
}

// ===== Rotation =====
function rotatePages() {
    state.rotation = (state.rotation + 90) % 360;
    fitToWidth().then(function() {
        return renderAllPages();
    }).then(function() {
        return renderThumbnails();
    }).then(function() {
        goToPage(state.currentPage);
        showToast('Rotado a ' + state.rotation + '°');
    });
}

// ===== Sidebar =====
function toggleSidebar() {
    state.sidebarOpen = !state.sidebarOpen;
    if (state.sidebarOpen) {
        dom.sidebar.classList.remove('collapsed');
    } else {
        dom.sidebar.classList.add('collapsed');
    }
}

// ===== Search =====
function toggleSearch() {
    state.searchOpen = !state.searchOpen;
    if (state.searchOpen) {
        dom.searchBar.classList.remove('hidden');
        dom.searchInput.focus();
    } else {
        dom.searchBar.classList.add('hidden');
        clearSearchHighlights();
        dom.searchInput.value = '';
        dom.searchResults.textContent = '';
        state.searchMatches = [];
        state.currentMatch = -1;
    }
}

function performSearch() {
    var query = dom.searchInput.value.trim().toLowerCase();
    clearSearchHighlights();
    state.searchMatches = [];
    state.currentMatch = -1;

    if (!query) {
        dom.searchResults.textContent = '';
        return;
    }

    var allSpans = document.querySelectorAll('.text-layer span');
    for (var i = 0; i < allSpans.length; i++) {
        var span = allSpans[i];
        var text = span.textContent.toLowerCase();
        if (text.includes(query)) {
            span.classList.add('highlight');
            state.searchMatches.push(span);
        }
    }

    if (state.searchMatches.length > 0) {
        state.currentMatch = 0;
        highlightCurrentMatch();
        dom.searchResults.textContent = '1 de ' + state.searchMatches.length;
    } else {
        dom.searchResults.textContent = 'Sin resultados';
    }
}

function highlightSearchMatches() {
    var query = dom.searchInput.value.trim().toLowerCase();
    if (!query) return;

    state.searchMatches = [];
    var allSpans = document.querySelectorAll('.text-layer span');
    for (var i = 0; i < allSpans.length; i++) {
        var span = allSpans[i];
        var text = span.textContent.toLowerCase();
        if (text.includes(query)) {
            span.classList.add('highlight');
            state.searchMatches.push(span);
        }
    }

    if (state.searchMatches.length > 0 && state.currentMatch >= 0) {
        state.currentMatch = Math.min(state.currentMatch, state.searchMatches.length - 1);
        highlightCurrentMatch();
        dom.searchResults.textContent = (state.currentMatch + 1) + ' de ' + state.searchMatches.length;
    }
}

function highlightCurrentMatch() {
    for (var i = 0; i < state.searchMatches.length; i++) {
        state.searchMatches[i].classList.remove('active');
    }
    if (state.currentMatch >= 0 && state.currentMatch < state.searchMatches.length) {
        var match = state.searchMatches[state.currentMatch];
        match.classList.add('active');
        match.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
}

function nextSearchMatch() {
    if (state.searchMatches.length === 0) return;
    state.currentMatch = (state.currentMatch + 1) % state.searchMatches.length;
    highlightCurrentMatch();
    dom.searchResults.textContent = (state.currentMatch + 1) + ' de ' + state.searchMatches.length;
}

function prevSearchMatch() {
    if (state.searchMatches.length === 0) return;
    state.currentMatch = (state.currentMatch - 1 + state.searchMatches.length) % state.searchMatches.length;
    highlightCurrentMatch();
    dom.searchResults.textContent = (state.currentMatch + 1) + ' de ' + state.searchMatches.length;
}

function clearSearchHighlights() {
    var spans = document.querySelectorAll('.text-layer span.highlight');
    for (var i = 0; i < spans.length; i++) {
        spans[i].classList.remove('highlight', 'active');
    }
}

// ===== Fullscreen =====
function toggleFullscreen() {
    if (!document.fullscreenElement) {
        document.documentElement.requestFullscreen().catch(function() {});
    } else {
        document.exitFullscreen().catch(function() {});
    }
}

// ===== Event Listeners =====
function setupEventListeners() {
    $('btnToggleSidebar').addEventListener('click', toggleSidebar);
    $('btnCloseSidebar').addEventListener('click', toggleSidebar);
    $('btnPrevPage').addEventListener('click', prevPage);
    $('btnNextPage').addEventListener('click', nextPage);
    $('btnZoomIn').addEventListener('click', zoomIn);
    $('btnZoomOut').addEventListener('click', zoomOut);
    $('zoomLevel').addEventListener('click', zoomFitWidth);
    $('btnSearch').addEventListener('click', toggleSearch);
    $('btnRotate').addEventListener('click', rotatePages);
    $('btnFullscreen').addEventListener('click', toggleFullscreen);

    dom.pageInput.addEventListener('change', function() {
        var val = parseInt(dom.pageInput.value);
        if (val >= 1 && val <= state.totalPages) {
            goToPage(val);
        } else {
            dom.pageInput.value = state.currentPage;
        }
    });

    dom.pageInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter') {
            dom.pageInput.blur();
        }
    });

    // Search
    var searchDebounce = null;
    dom.searchInput.addEventListener('input', function() {
        clearTimeout(searchDebounce);
        searchDebounce = setTimeout(performSearch, 300);
    });

    dom.searchInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter') {
            if (e.shiftKey) {
                prevSearchMatch();
            } else {
                nextSearchMatch();
            }
        }
        if (e.key === 'Escape') {
            toggleSearch();
        }
    });

    $('btnSearchNext').addEventListener('click', nextSearchMatch);
    $('btnSearchPrev').addEventListener('click', prevSearchMatch);
    $('btnCloseSearch').addEventListener('click', toggleSearch);

    // Keyboard shortcuts
    document.addEventListener('keydown', function(e) {
        if (e.target.tagName === 'INPUT') return;

        if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {
            if (!state.searchOpen) { e.preventDefault(); nextPage(); }
        }
        if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
            if (!state.searchOpen) { e.preventDefault(); prevPage(); }
        }
        if (e.key === 'Home') { e.preventDefault(); goToPage(1); }
        if (e.key === 'End') { e.preventDefault(); goToPage(state.totalPages); }

        if (e.ctrlKey && e.key === 'f') {
            e.preventDefault();
            if (!state.searchOpen) toggleSearch();
            else dom.searchInput.focus();
        }
        if (e.ctrlKey && e.key === '=') { e.preventDefault(); zoomIn(); }
        if (e.ctrlKey && e.key === '-') { e.preventDefault(); zoomOut(); }
        if (e.ctrlKey && e.key === '0') { e.preventDefault(); zoomFitWidth(); }

        if (e.key === 'r' || e.key === 'R') { rotatePages(); }
        if (e.key === 'F11') { e.preventDefault(); toggleFullscreen(); }

        if (e.altKey && (e.key === 't' || e.key === 'T')) { e.preventDefault(); toggleSidebar(); }
    });

    // Ctrl+Scroll zoom
    dom.viewerContainer.addEventListener('wheel', function(e) {
        if (e.ctrlKey) {
            e.preventDefault();
            if (e.deltaY < 0) {
                zoomIn();
            } else {
                zoomOut();
            }
        }
    }, { passive: false });

    // Window resize
    var resizeTimer;
    window.addEventListener('resize', function() {
        clearTimeout(resizeTimer);
        resizeTimer = setTimeout(function() {
            if (state.pdf) {
                zoomFitWidth();
            }
        }, 250);
    });
}

// ===== Initialize =====
function init() {
    setupFileHandlers();
    setupEventListeners();
    setupScrollTracking();
}

init();
