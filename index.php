<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Smart Career Path Advisor | Athar AI Lab</title>
    <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0%25' stop-color='%230f172a'/%3E%3Cstop offset='100%25' stop-color='%230f4c81'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='64' height='64' rx='16' fill='url(%23g)'/%3E%3Ccircle cx='32' cy='32' r='19' fill='none' stroke='%23e2e8f0' stroke-width='2.5' opacity='0.85'/%3E%3Cpolygon points='32,16 37,32 32,29 27,32' fill='%2338bdf8'/%3E%3Cpolygon points='32,48 27,32 32,35 37,32' fill='%23ffffff' opacity='0.75'/%3E%3Ccircle cx='32' cy='32' r='3' fill='%23ffffff'/%3E%3C/svg%3E">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="assets/css/style.css" rel="stylesheet">
</head>
<body>
<nav class="navbar navbar-dark app-header mb-4">
    <div class="container">
        <span class="navbar-brand fw-semibold mb-0">Smart Career Path Advisor (RAG + Tools)</span>
        <span class="badge text-bg-light text-dark">Week 05 - Athar Initiative - ITI </span>
    </div>
</nav>

<main class="container pb-5">
    <div class="row g-4">
        <div class="col-lg-5">
            <div class="card">
                <div class="card-body p-4">
                    <h5 class="card-title fw-semibold mb-1">Student Profile Input</h5>
                    <p class="text-muted small mb-3">
                        Enter your own courses, skills, and interests so recommendations reflect your profile rather than outside pressure.
                    </p>
                    <form id="advisorForm">
                        <div class="mb-3">
                            <label for="courses" class="form-label fw-medium">Completed or Favorite Courses</label>
                            <input type="text" class="form-control" id="courses" placeholder="e.g., Python, Databases, Data Mining, OOP">
                        </div>
                        <div class="mb-3">
                            <label for="skills" class="form-label fw-medium">Technical Skills &amp; Tools</label>
                            <input type="text" class="form-control" id="skills" placeholder="e.g., SQL, Python, REST APIs, Statistics">
                        </div>
                        <div class="mb-3">
                            <label for="interests" class="form-label fw-medium">What Type of Work Do You Enjoy?</label>
                            <textarea class="form-control" id="interests" rows="2" placeholder="e.g., Analyzing datasets and building predictive models"></textarea>
                        </div>
                        <div class="mb-3">
                            <label for="externalAdvice" class="form-label fw-medium">Advice Heard from Older Peers (Optional)</label>
                            <input type="text" class="form-control" id="externalAdvice" placeholder="e.g., Everyone says I must choose frontend or cybersecurity">
                        </div>
                        <div class="d-grid gap-2">
                            <button type="submit" class="btn btn-primary" id="submitBtn">Analyze Career Fit</button>
                            <button type="button" class="btn btn-outline-secondary btn-sm" id="sampleBtn">Load Sample Student Case</button>
                            <button type="button" class="btn btn-outline-secondary btn-sm" id="clearBtn">Clear Fields</button>
                        </div>
                    </form>
                </div>
            </div>
        </div>

        <div class="col-lg-7">
            <div id="alertBox" class="alert alert-danger d-none" role="alert"></div>

            <div id="loadingBox" class="card d-none">
                <div class="card-body p-4 text-center">
                    <div class="spinner-border text-primary mb-2" role="status"></div>
                    <p class="mb-0 text-muted">Retrieving track guide and evaluating fit...</p>
                </div>
            </div>

            <div id="resultContainer" class="d-none">
                <div class="card mb-3">
                    <div class="card-body p-4">
                        <div class="d-flex justify-content-between align-items-center gap-2 mb-2">
                            <h5 class="card-title fw-semibold mb-0">Objective Recommendation</h5>
                            <div class="d-flex align-items-center gap-2">
                                <button type="button" id="copyAdviceBtn" class="btn btn-sm btn-outline-secondary">Copy</button>
                                <span id="modeBadge" class="badge text-bg-info"></span>
                            </div>
                        </div>
                        <p id="peerNote" class="small text-secondary mb-3"></p>
                        <div id="adviceOutput" class="advice-box"></div>
                    </div>
                </div>

                <div class="card mb-3">
                    <div class="card-body p-4">
                        <h6 class="card-title fw-semibold mb-3">Top Matched Tracks &amp; Actionable Next Steps</h6>
                        <div id="tracksOutput" class="row g-3"></div>
                    </div>
                </div>

                <div class="card">
                    <div class="card-body p-4">
                        <h6 class="card-title fw-semibold mb-2">Retrieved Knowledge Base Context (RAG)</h6>
                        <div id="ragOutput" class="small text-muted"></div>
                    </div>
                </div>
            </div>
        </div>
    </div>
</main>

<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.8/dist/js/bootstrap.bundle.min.js"></script>
<script src="assets/js/app.js"></script>
</body>
</html>