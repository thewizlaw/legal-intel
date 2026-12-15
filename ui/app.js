let sections = [];
let filteredSections = [];

let selectedSection = null;


// =========================
// LOAD DATA
// =========================

async function loadSections() {

    try {

        const response = await fetch(
            "../output/bns_sections.json"
        );

        if (!response.ok) {
            throw new Error("Could not load JSON");
        }

        sections = await response.json();

        filteredSections = [...sections];

        console.log("Loaded sections:", sections.length);

        initializeUI();

    } catch (error) {

        console.error(error);

        document.getElementById("sectionList").innerHTML = `
            <div style="padding:20px;color:red">
                Failed to load BNS data.
                <br><br>
                Make sure you are running a local server.
            </div>
        `;
    }
}


// =========================
// INITIALIZE
// =========================

function initializeUI() {

    document.getElementById("sectionCount")
        .textContent = sections.length;

    populateChapterFilter();

    renderSectionList();
}


// =========================
// CHAPTER FILTER
// =========================

function populateChapterFilter() {

    const chapters = [
        ...new Set(
            sections
                .map(section => section.chapter)
                .filter(Boolean)
        )
    ];

    const select =
        document.getElementById("chapterFilter");

    chapters.forEach(chapter => {

        const option =
            document.createElement("option");

        option.value = chapter;
        option.textContent = chapter;

        select.appendChild(option);
    });
}


// =========================
// RENDER SECTION LIST
// =========================

function renderSectionList() {

    const container =
        document.getElementById("sectionList");

    container.innerHTML = "";

    document.getElementById("resultCount")
        .textContent = filteredSections.length;


    filteredSections.forEach(section => {

        const item =
            document.createElement("div");

        item.className = "section-item";

        if (
            selectedSection &&
            selectedSection.section === section.section
        ) {
            item.classList.add("active");
        }


        const preview =
            section.text
                .replace(/\s+/g, " ")
                .substring(0, 120);


        item.innerHTML = `

            <div class="section-title">

                <span>§ ${section.section}</span>

                <span>
                    ${escapeHTML(section.heading)}
                </span>

            </div>

            <div class="section-preview">
                ${escapeHTML(preview)}...
            </div>

        `;


        item.addEventListener(
            "click",
            () => showSection(section)
        );


        container.appendChild(item);

    });
}


// =========================
// SHOW SECTION
// =========================

function showSection(section) {

    selectedSection = section;


    document
        .getElementById("emptyState")
        .classList.add("hidden");

    document
        .getElementById("sectionViewer")
        .classList.remove("hidden");


    document.getElementById("sectionNumber")
        .textContent = section.section;


    document.getElementById("sectionHeading")
        .textContent = cleanHeading(
            section.heading
        );


    document.getElementById("chapter")
        .textContent =
        section.chapter || "Bharatiya Nyaya Sanhita";


    document.getElementById("page")
        .textContent =
        section.page ?? "—";


    document.getElementById("sectionText")
        .textContent = section.text;


    document.getElementById("sourceVersion")
        .textContent =
        section.source_version || "Unknown";


    renderSectionList();
}


// =========================
// SEARCH
// =========================

document
    .getElementById("searchInput")
    .addEventListener("input", applyFilters);


document
    .getElementById("chapterFilter")
    .addEventListener("change", applyFilters);


function applyFilters() {

    const search =
        document
            .getElementById("searchInput")
            .value
            .toLowerCase()
            .trim();


    const chapter =
        document
            .getElementById("chapterFilter")
            .value;


    filteredSections =
        sections.filter(section => {

            const matchesSearch =
                !search ||

                String(section.section)
                    .includes(search) ||

                section.heading
                    .toLowerCase()
                    .includes(search) ||

                section.text
                    .toLowerCase()
                    .includes(search);


            const matchesChapter =
                chapter === "all" ||
                section.chapter === chapter;


            return matchesSearch &&
                   matchesChapter;
        });


    renderSectionList();
}


// =========================
// CLEAN HEADING
// =========================

function cleanHeading(heading) {

    if (!heading) {
        return "";
    }


    // Remove subsection text accidentally
    // included in the heading.

    return heading
        .replace(/––?\s*\(\d+\).*$/, "")
        .replace(/—\s*\(\d+\).*$/, "")
        .trim();
}


// =========================
// HTML ESCAPE
// =========================

function escapeHTML(text) {

    const div =
        document.createElement("div");

    div.textContent = text;

    return div.innerHTML;
}


// =========================
// START
// =========================

loadSections();