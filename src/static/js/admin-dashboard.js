/**
 * Admin Dashboard Controller
 */
(function () {
    var API_BASE = "/api";
    var token = sessionStorage.getItem("admin_token");
    var adminRole = sessionStorage.getItem("admin_role") || "admin";
    var isSuperAdmin = adminRole === "super_admin";
    var PAGE_SIZE = 8;

    if (!token) {
        window.location.href = "/";
        return;
    }

    document.getElementById("adminNameDisplay").textContent = sessionStorage.getItem("admin_name") || "Admin";
    document.getElementById("roleDisplay").textContent = isSuperAdmin ? "Super Admin" : "Admin";

    function authHeaders() {
        return { "Authorization": "Bearer " + token, "Content-Type": "application/json" };
    }

    async function apiFetch(url, options) {
        options = options || {};
        options.headers = Object.assign(authHeaders(), options.headers || {});
        var resp = await fetch(API_BASE + url, options);
        if (resp.status === 401) {
            sessionStorage.clear();
            window.location.href = "/";
            return null;
        }
        return resp;
    }

    function setButtonLoading(button, isLoading, loadingText) {
        if (!button) return;
        if (isLoading) {
            if (!button.dataset.originalText) button.dataset.originalText = button.innerHTML;
            button.disabled = true;
            button.classList.add("is-loading");
            if (loadingText) button.innerHTML = loadingText;
            return;
        }
        button.disabled = false;
        button.classList.remove("is-loading");
        if (button.dataset.originalText) button.innerHTML = button.dataset.originalText;
    }

    function openModal(id) {
        document.getElementById(id).classList.remove("hidden");
        document.body.classList.add("modal-open");
    }

    function resetMessage(id) {
        var el = document.getElementById(id);
        if (!el) return;
        el.textContent = "";
        el.classList.add("hidden");
    }

    function showMessage(id, html) {
        var el = document.getElementById(id);
        if (!el) return;
        el.innerHTML = html;
        el.classList.remove("hidden");
    }

    // ============================================
    // Loading Overlay
    // ============================================
    function showLoading(msg) {
        var overlay = document.createElement("div");
        overlay.id = "loadingOverlay";
        overlay.className = "loading-overlay";
        overlay.innerHTML = "<div class='loading-card'><div class='spinner-ring'></div><div class='spinner-text'>" + (msg || "Processing...") + "</div></div>";
        document.body.appendChild(overlay);
    }

    function hideLoading() {
        var el = document.getElementById("loadingOverlay");
        if (el) el.remove();
    }

    // ============================================
    // Pagination Helper
    // ============================================
    function renderPagination(containerId, totalItems, currentPage, onPageChange) {
        var container = document.getElementById(containerId);
        if (!container) return;
        var totalPages = Math.ceil(totalItems / PAGE_SIZE);
        if (totalPages <= 1) { container.innerHTML = ""; return; }

        var html = "<button " + (currentPage <= 1 ? "disabled" : "") + " data-page='" + (currentPage - 1) + "'>‹</button>";
        for (var i = 1; i <= totalPages; i++) {
            html += "<button class='" + (i === currentPage ? "active" : "") + "' data-page='" + i + "'>" + i + "</button>";
        }
        html += "<button " + (currentPage >= totalPages ? "disabled" : "") + " data-page='" + (currentPage + 1) + "'>›</button>";
        html += "<span class='pagination-info'>" + totalItems + " total</span>";
        container.innerHTML = html;

        container.querySelectorAll("button[data-page]").forEach(function (btn) {
            btn.addEventListener("click", function () {
                var page = parseInt(this.dataset.page);
                if (page >= 1 && page <= totalPages) onPageChange(page);
            });
        });
    }

    function paginate(arr, page) {
        var start = (page - 1) * PAGE_SIZE;
        return arr.slice(start, start + PAGE_SIZE);
    }

    // ============================================
    // Navigation
    // ============================================

    var navLinks = document.querySelectorAll(".sidebar-nav a[data-section]");
    navLinks.forEach(function (link) {
        link.addEventListener("click", function (e) {
            e.preventDefault();
            var section = this.getAttribute("data-section");
            showSection(section);
            navLinks.forEach(function (l) { l.classList.remove("active"); });
            this.classList.add("active");
        });
    });

    function showSection(name) {
        document.querySelectorAll(".section-panel").forEach(function (el) {
            el.classList.remove("active");
        });
        var sectionId = "section" + name.charAt(0).toUpperCase() + name.slice(1);
        var el = document.getElementById(sectionId);
        if (el) el.classList.add("active");

        if (name === "dashboard") loadDashboard();
        if (name === "jobs") loadJobs();
        if (name === "candidates") loadCandidates();
        if (name === "interviews") loadInterviews();
    }

    document.getElementById("logoutBtn").addEventListener("click", function (e) {
        e.preventDefault();
        sessionStorage.clear();
        window.location.href = "/";
    });

    // ============================================
    // Dashboard
    // ============================================

    var dashboardPage = 1;
    var dashboardData = [];

    async function loadDashboard() {
        var jobsResp = await apiFetch("/admin/jobs");
        var candidatesResp = await apiFetch("/admin/candidates");
        var interviewsResp = await apiFetch("/admin/interviews");

        if (!jobsResp || !candidatesResp || !interviewsResp) return;

        var jobs = await jobsResp.json();
        var candidates = await candidatesResp.json();
        var interviews = await interviewsResp.json();

        document.getElementById("statOpenJobs").textContent = jobs.filter(function (j) { return j.Status === "open"; }).length;
        document.getElementById("statTotalCandidates").textContent = candidates.length;
        document.getElementById("statPendingInterviews").textContent = interviews.filter(function (i) { return i.Status === "pending"; }).length;
        document.getElementById("statCompletedInterviews").textContent = interviews.filter(function (i) { return i.Status === "completed"; }).length;

        dashboardData = interviews;
        dashboardPage = 1;
        renderDashboardTable();
    }

    function renderDashboardTable() {
        var rows = paginate(dashboardData, dashboardPage);
        var tbody = document.getElementById("recentInterviewsBody");
        tbody.innerHTML = rows.map(function (i) {
            return "<tr>" +
                "<td>" + i.InterviewId + "</td>" +
                "<td>" + (i.CandidateName || "") + "</td>" +
                "<td>" + (i.JobTitle || i.JobRole) + "</td>" +
                "<td><span class='badge badge-" + i.Status + "'>" + i.Status + "</span></td>" +
                "<td>" + (i.OverallScore != null ? i.OverallScore : "-") + "</td>" +
                "<td>" + formatDate(i.CreatedAt) + "</td>" +
                "</tr>";
        }).join("");
        renderPagination("dashboardPagination", dashboardData.length, dashboardPage, function (p) {
            dashboardPage = p;
            renderDashboardTable();
        });
    }

    // ============================================
    // Jobs
    // ============================================

    var jobsPage = 1;
    var jobsData = [];

    async function loadJobs() {
        var status = document.getElementById("jobStatusFilter").value;
        var url = "/admin/jobs" + (status ? "?status=" + status : "");
        var resp = await apiFetch(url);
        if (!resp) return;
        jobsData = await resp.json();
        jobsPage = 1;
        renderJobsTable();
    }

    function renderJobsTable() {
        var rows = paginate(jobsData, jobsPage);
        document.getElementById("jobsTableBody").innerHTML = rows.map(function (j) {
            var qBtn = "";
            if (j.QuestionCount > 0) {
                qBtn = "<span class='badge badge-completed'>✅ " + j.QuestionCount + "</span>";
            } else {
                qBtn = "<button class='btn btn-secondary btn-compact' onclick='generateQuestions(" + j.JobId + ", this)'>Generate</button>";
            }
            var deleteBtn = isSuperAdmin ? " <button class='btn btn-danger btn-compact' onclick='deleteJob(" + j.JobId + ")'>Delete</button>" : "";
            return "<tr>" +
                "<td>" + j.JobId + "</td>" +
                "<td>" + j.Title + "</td>" +
                "<td>" + (j.Department || "-") + "</td>" +
                "<td>" + j.ExperienceMinYears + "-" + j.ExperienceMaxYears + " yrs</td>" +
                "<td>" + j.FilledCount + "/" + j.TotalOpenings + "</td>" +
                "<td>" + (j.QuestionCount || 0) + "</td>" +
                "<td><span class='badge badge-" + j.Status + "'>" + j.Status + "</span></td>" +
                "<td>" + qBtn + deleteBtn + "</td>" +
                "</tr>";
        }).join("");
        renderPagination("jobsPagination", jobsData.length, jobsPage, function (p) {
            jobsPage = p;
            renderJobsTable();
        });
    }

    document.getElementById("jobStatusFilter").addEventListener("change", loadJobs);

    document.getElementById("btnCreateJob").addEventListener("click", function () {
        document.getElementById("createJobForm").reset();
        resetMessage("createJobError");
        resetMessage("createJobSuccess");
        openModal("createJobModal");
    });

    document.getElementById("createJobForm").addEventListener("submit", async function (e) {
        e.preventDefault();
        resetMessage("createJobError");
        resetMessage("createJobSuccess");
        var form = new FormData(this);
        var data = {};
        form.forEach(function (v, k) { data[k] = v; });
        data.experience_min_years = parseInt(data.experience_min_years) || 0;
        data.experience_max_years = parseInt(data.experience_max_years) || 99;
        data.total_openings = parseInt(data.total_openings) || 1;

        var submitBtn = document.getElementById("btnSubmitJob");
        setButtonLoading(submitBtn, true, "Creating...");
        var resp = await apiFetch("/admin/jobs", { method: "POST", body: JSON.stringify(data) });
        if (!resp) { setButtonLoading(submitBtn, false); return; }
        if (!resp.ok) {
            var err = await resp.json();
            document.getElementById("createJobError").textContent = err.detail || "Failed";
            document.getElementById("createJobError").classList.remove("hidden");
            setButtonLoading(submitBtn, false);
            return;
        }
        showMessage("createJobSuccess", "Job position created successfully.");
        this.reset();
        setButtonLoading(submitBtn, false);
        loadJobs();
    });

    window.generateQuestions = async function (jobId, btn) {
        if (btn) {
            setButtonLoading(btn, true, "Generating...");
        }
        var resp = await apiFetch("/admin/jobs/" + jobId + "/generate-questions", { method: "POST" });
        if (btn) setButtonLoading(btn, false);
        if (resp && resp.ok) {
            loadJobs();
        } else {
            alert("Failed to generate questions.");
        }
    };

    window.deleteJob = async function (jobId) {
        if (!confirm("Are you sure? This will delete all interviews and questions for this job.")) return;
        showLoading("Deleting job...");
        var resp = await apiFetch("/admin/jobs/" + jobId, { method: "DELETE" });
        hideLoading();
        if (resp && resp.ok) { loadJobs(); }
        else { var err = await resp.json(); alert(err.detail || "Failed to delete job"); }
    };

    // ============================================
    // Candidates
    // ============================================

    var candidatesPage = 1;
    var candidatesData = [];

    async function loadCandidates() {
        var search = document.getElementById("candidateSearch").value;
        var url = "/admin/candidates" + (search ? "?search=" + encodeURIComponent(search) : "");
        var resp = await apiFetch(url);
        if (!resp) return;
        candidatesData = await resp.json();
        candidatesPage = 1;
        renderCandidatesTable();
    }

    function renderCandidatesTable() {
        var rows = paginate(candidatesData, candidatesPage);
        document.getElementById("candidatesTableBody").innerHTML = rows.map(function (c) {
            var deleteBtn = isSuperAdmin ? "<button class='btn btn-danger btn-compact' onclick='deleteCandidate(" + c.CandidateId + ")'>Delete</button>" : "";
            return "<tr>" +
                "<td>" + c.CandidateId + "</td>" +
                "<td>" + c.FullName + "</td>" +
                "<td>" + c.Email + "</td>" +
                "<td>" + (c.Phone || "-") + "</td>" +
                "<td>" + formatDate(c.CreatedAt) + "</td>" +
                "<td>" + deleteBtn + "</td>" +
                "</tr>";
        }).join("");
        renderPagination("candidatesPagination", candidatesData.length, candidatesPage, function (p) {
            candidatesPage = p;
            renderCandidatesTable();
        });
    }

    document.getElementById("candidateSearch").addEventListener("input", debounce(loadCandidates, 400));

    document.getElementById("btnCreateCandidate").addEventListener("click", function () {
        document.getElementById("createCandidateForm").reset();
        resetMessage("createCandidateError");
        resetMessage("createCandidateSuccess");
        openModal("createCandidateModal");
    });

    document.getElementById("createCandidateForm").addEventListener("submit", async function (e) {
        e.preventDefault();
        resetMessage("createCandidateError");
        resetMessage("createCandidateSuccess");
        var form = new FormData(this);
        var data = {};
        form.forEach(function (v, k) { data[k] = v; });

        var submitBtn = document.getElementById("btnSubmitCandidate");
        setButtonLoading(submitBtn, true, "Saving...");
        var resp = await apiFetch("/admin/candidates", { method: "POST", body: JSON.stringify(data) });
        if (!resp) { setButtonLoading(submitBtn, false); return; }
        if (!resp.ok) {
            var err = await resp.json();
            document.getElementById("createCandidateError").textContent = err.detail || "Failed";
            document.getElementById("createCandidateError").classList.remove("hidden");
            setButtonLoading(submitBtn, false);
            return;
        }
        showMessage("createCandidateSuccess", "Candidate added successfully.");
        this.reset();
        setButtonLoading(submitBtn, false);
        loadCandidates();
    });

    // ============================================
    // Interviews
    // ============================================

    var interviewsPage = 1;
    var interviewsData = [];

    async function loadInterviews() {
        var status = document.getElementById("interviewStatusFilter").value;
        var jobId = document.getElementById("interviewJobFilter").value;
        var params = [];
        if (status) params.push("status=" + status);
        if (jobId) params.push("job_id=" + jobId);
        var url = "/admin/interviews" + (params.length ? "?" + params.join("&") : "");

        var resp = await apiFetch(url);
        if (!resp) return;
        interviewsData = await resp.json();
        interviewsPage = 1;
        renderInterviewsTable();

        // Populate job filter
        var jobResp = await apiFetch("/admin/jobs");
        if (jobResp && jobResp.ok) {
            var jobs = await jobResp.json();
            var select = document.getElementById("interviewJobFilter");
            var currentVal = select.value;
            select.innerHTML = "<option value=''>All Jobs</option>" +
                jobs.map(function (j) {
                    return "<option value='" + j.JobId + "'" + (currentVal == j.JobId ? " selected" : "") + ">" + j.Title + "</option>";
                }).join("");
        }
    }

    function renderInterviewsTable() {
        var rows = paginate(interviewsData, interviewsPage);
        document.getElementById("interviewsTableBody").innerHTML = rows.map(function (i) {
            var actions = "";
            if (i.Status === "completed") {
                actions = "<button class='btn btn-secondary btn-compact' onclick='viewReport(" + i.InterviewId + ", this)'>Report</button>";
            }
            return "<tr>" +
                "<td>" + i.InterviewId + "</td>" +
                "<td>" + (i.CandidateName || "") + "<br><small style='color:var(--text-muted);font-size:0.75rem'>" + (i.CandidateEmail || "") + "</small></td>" +
                "<td>" + (i.JobTitle || i.JobRole) + "</td>" +
                "<td><span class='badge badge-" + i.Status + "'>" + i.Status + "</span></td>" +
                "<td>" + (i.OverallScore != null ? i.OverallScore : "-") + "</td>" +
                "<td>" + (i.ViolationCount || 0) + "</td>" +
                "<td>" + (i.EmailSent ? "✅" : "❌") + "</td>" +
                "<td>" + formatDate(i.CreatedAt) + "</td>" +
                "<td>" + actions + "</td>" +
                "</tr>";
        }).join("");
        renderPagination("interviewsPagination", interviewsData.length, interviewsPage, function (p) {
            interviewsPage = p;
            renderInterviewsTable();
        });
    }

    document.getElementById("interviewStatusFilter").addEventListener("change", loadInterviews);
    document.getElementById("interviewJobFilter").addEventListener("change", loadInterviews);

    document.getElementById("btnCreateInterview").addEventListener("click", async function () {
        document.getElementById("createInterviewForm").reset();
        resetMessage("createInterviewError");
        resetMessage("createInterviewSuccess");
        document.getElementById("btnSubmitInterview").disabled = false;
        setButtonLoading(this, true, "Loading...");

        // Populate dropdowns
        var candidatesResp = await apiFetch("/admin/candidates");
        var jobsResp = await apiFetch("/admin/jobs?status=open");

        if (candidatesResp && candidatesResp.ok) {
            var candidates = await candidatesResp.json();
            document.getElementById("interviewCandidateSelect").innerHTML =
                "<option value=''>-- Select Candidate --</option>" +
                candidates.map(function (c) {
                    return "<option value='" + c.CandidateId + "'>" + c.FullName + " (" + c.Email + ")</option>";
                }).join("");
        }

        if (jobsResp && jobsResp.ok) {
            var jobs = await jobsResp.json();
            document.getElementById("interviewJobSelect").innerHTML =
                "<option value=''>-- Select Job --</option>" +
                jobs.map(function (j) {
                    return "<option value='" + j.JobId + "'>" + j.Title + " (" + j.Department + ")</option>";
                }).join("");
        }

        setButtonLoading(this, false);
        openModal("createInterviewModal");
    });

    document.getElementById("createInterviewForm").addEventListener("submit", async function (e) {
        e.preventDefault();
        resetMessage("createInterviewError");
        resetMessage("createInterviewSuccess");
        var submitBtn = document.getElementById("btnSubmitInterview");
        setButtonLoading(submitBtn, true, "Scheduling...");

        var form = new FormData(this);
        var data = {
            candidate_id: parseInt(form.get("candidate_id")),
            job_id: parseInt(form.get("job_id")),
            total_questions: parseInt(form.get("total_questions")) || 5
        };

        var resp = await apiFetch("/admin/interviews", { method: "POST", body: JSON.stringify(data) });
        if (!resp) { setButtonLoading(submitBtn, false); return; }

        if (!resp.ok) {
            var err = await resp.json();
            document.getElementById("createInterviewError").textContent = err.detail || "Failed to schedule";
            document.getElementById("createInterviewError").classList.remove("hidden");
            setButtonLoading(submitBtn, false);
            return;
        }

        var result = await resp.json();
        showMessage(
            "createInterviewSuccess",
            "<strong>Interview scheduled successfully.</strong><br>" +
            "Email sent: " + (result.email_sent ? "Yes" : "No, check SMTP settings") + "<br>" +
            "Expires: " + result.expires_at +
            "<div class='success-link-block'><span>Interview Link</span><a href='" + result.interview_link + "' target='_blank' rel='noopener noreferrer'>" + result.interview_link + "</a></div>"
        );

        setButtonLoading(submitBtn, false);
        loadInterviews();
    });

    window.viewReport = function (interviewId, btn) {
        setButtonLoading(btn, true, "Opening...");
        window.open("/interview/report/" + interviewId, "_blank");
        setTimeout(function () { setButtonLoading(btn, false); }, 600);
    };

    // ============================================
    // Helpers
    // ============================================

    window.closeModal = function (id) {
        document.getElementById(id).classList.add("hidden");
        if (!document.querySelector(".admin-modal:not(.hidden)")) {
            document.body.classList.remove("modal-open");
        }
    };

    window.deleteCandidate = async function (candidateId) {
        if (!confirm("Are you sure? This will delete all interviews for this candidate.")) return;
        showLoading("Deleting candidate...");
        var resp = await apiFetch("/admin/candidates/" + candidateId, { method: "DELETE" });
        hideLoading();
        if (resp && resp.ok) { loadCandidates(); }
        else { var err = await resp.json(); alert(err.detail || "Failed to delete candidate"); }
    };

    function formatDate(dateStr) {
        if (!dateStr) return "-";
        return dateStr;
    }

    function debounce(fn, ms) {
        var timer;
        return function () {
            clearTimeout(timer);
            timer = setTimeout(fn, ms);
        };
    }

    // ============================================
    // Init
    // ============================================

    loadDashboard();
})();
