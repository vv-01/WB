// mock-server.js
// Express mock server for WB API

const express = require("express");
const jwt = require("jsonwebtoken");
const bodyParser = require("body-parser");
const cors = require("cors");

const app = express();
app.use(
  cors({
    origin: "*", // Allows all origins to access this server
    methods: ["*"], // Allow specific HTTP methods
    allowedHeaders: ["*"], // Allow these headers
    exposedHeaders: ["*"], // Expose these headers to the client
    credentials: true, // Allow cookies and authorization headers with requests
    maxAge: 3600, // Cache pre-flight response for 1 hour (optional)
  })
);
app.use(bodyParser.json());

const PORT = 3040;
const JWT_SECRET = "mocksecret"; // Change as needed

// --- Auth Middleware ---
function authenticateToken(req, res, next) {
  const authHeader = req.headers["authorization"];
  const token = authHeader && authHeader.split(" ")[1];
  if (!token) return res.status(401).json({ error: "Missing token" });
  jwt.verify(token, JWT_SECRET, (err, user) => {
    if (err) return res.status(403).json({ error: "Invalid token" });
    req.user = user;
    next();
  });
}

// --- Mock Login ---
const fs = require("fs");
const path = require("path");

// Load themes and surveys
const themes = JSON.parse(
  fs.readFileSync(path.join(__dirname, "Learning_Path.json"))
);
const survey1 = JSON.parse(
  fs.readFileSync(path.join(__dirname, "Strength_Survey.json"))
);
const survey2 = JSON.parse(
  fs.readFileSync(path.join(__dirname, "Self_Paced_Learning.json"))
);

function getSurveyForTheme(themeId) {
  if (themeId === 1) return survey1.survey;
  else if (themeId === 2) return survey2.survey;
  else return null;
}

// In-memory state for mock flow
let userSessions = {}; // { user_id: { themeId, assessmentId, answers, completed } }

app.post("/api/v1/auth/login", (req, res) => {
  const { email, password } = req.body;
  if (email && password) {
    // Always succeed for mock
    const user = {
      user_id: 1,
      email,
      name: "Mock User",
      role: "user",
      status: {},
      created_at: new Date().toISOString(),
      last_login: new Date().toISOString(),
      preferences: {},
    };
    const token = jwt.sign(user, JWT_SECRET, { expiresIn: "1h" });
    userSessions[user.user_id] = {
      themeId: null,
      assessmentId: null,
      answers: [],
      completed: false,
      status: {},
    };
    res.json({ user, token });
  } else {
    res.status(400).json({ error: "Missing credentials" });
  }
});

// --- Show Themes after login ---
app.get("/api/v1/themes", authenticateToken, (req, res) => {
  const userStatus = userSessions[req.user.user_id].status;
  const themesWithStatus = themes.paths.map((theme) => {
    let status = userStatus[theme.id];
    if (!status) {
      // Default status logic: id 1 is done, id 2 is start, others unavailable
      if (theme.id === 1) status = "done";
      else if (theme.id === 2) status = "start";
      else status = "unavailable";
    }
    return { ...theme, status };
  });
  res.json(themesWithStatus);
});

// --- Start Assessment by selecting a theme ---
app.post("/api/v1/assessment/start", authenticateToken, (req, res) => {
  const { themeId } = req.body;
  if (!themeId) return res.status(400).json({ error: "themeId required" });
  userSessions[req.user.user_id].themeId = themeId;
  userSessions[req.user.user_id].assessmentId = Date.now(); // mock assessment id
  userSessions[req.user.user_id].answers = [];
  userSessions[req.user.user_id].completed = false;
  userSessions[req.user.user_id].status[themeId] = "start";
  res.json({ assessmentId: userSessions[req.user.user_id].assessmentId });
});

// --- Get Survey Questions for selected theme ---
app.get("/api/v1/questions", authenticateToken, (req, res) => {
  const session = userSessions[req.user.user_id];
  if (!session.themeId)
    return res.status(400).json({ error: "No theme selected" });
  let survey;
  if (session.themeId == 1) survey = survey1.survey;
  else if (session.themeId == 2) survey = survey2.survey;
  else return res.status(404).json({ error: "Survey not found for theme" });
  res.json(survey);
});

// --- Submit Answers ---
// --- Submit Answers and mark assessment complete ---
app.post("/api/v1/assessment/answer", authenticateToken, (req, res) => {
  const { answers } = req.body;
  if (!answers || !Array.isArray(answers)) {
    return res.status(400).json({ error: "Answers required" });
  }

  const session = userSessions[req.user.user_id];
  if (!session.assessmentId) {
    return res.status(400).json({ error: "Assessment not started" });
  }

  // Load correct survey
  let survey;
  if (session.themeId == 1) survey = survey1.survey;
  else if (session.themeId == 2) survey = survey2.survey;
  else return res.status(404).json({ error: "Survey not found for theme" });

  // Validate and enrich answers
  const validatedAnswers = [];

  for (const answer of answers) {
    const questionId = answer.questionId;
    const responseKind = answer.responseKind;

    if (typeof questionId !== "number") {
      return res
        .status(400)
        .json({ error: `Invalid questionId: ${questionId}` });
    }

    let foundQuestion = null;
    let validKinds = [];

    for (const section of survey) {
      const question = section.questions.find((q) => q.id === questionId);
      if (question) {
        foundQuestion = question;
        validKinds = section.responseKinds;
        break;
      }
    }

    if (!foundQuestion) {
      return res
        .status(400)
        .json({ error: `Question not found for ID: ${questionId}` });
    }

    if (!validKinds.includes(responseKind)) {
      return res.status(400).json({
        error: `Invalid responseKind: ${responseKind} for questionId: ${questionId}`,
      });
    }

    validatedAnswers.push({
      questionId,
      questionText: foundQuestion.text,
      responseKind,
    });
  }

  session.answers = validatedAnswers;
  session.completed = true;
  session.status[session.themeId] = "completed";

  res.json({ message: "Answers saved and assessment marked as completed" });
});

// --- Mark Survey as Completed ---

// --- Display AI Summaries for the assessment ---
// --- AI Summary stub ---
function generate_summary(assessment_id, subject_results) {
  let text = `AI Summary for Assessment ${assessment_id}:\n`;
  for (const r of subject_results) {
    text += `- Subject ${r.subject_id}: score=${r.normalized_score}\n`;
  }
  return text;
}

app.get("/api/v1/ai_summaries", authenticateToken, (req, res) => {
  const session = userSessions[req.user.user_id];
  if (!session.completed) {
    return res.status(400).json({ error: "Assessment not completed" });
  }

  // Map responseKind to normalized score
  const scoreMap = {
    "Strongly Disagree": 0.0,
    Disagree: 0.25,
    Neutral: 0.5,
    Agree: 0.75,
    "Strongly Agree": 1.0,
  };

  // Convert score to label/emoji
  function scoreLabel(score) {
    if (score >= 0.9) return "🌟 Excellent";
    if (score >= 0.75) return "👍 Good";
    if (score >= 0.5) return "🟡 Average";
    return "🔻 Needs Work";
  }

  // Build subject result objects
  const subject_results = (session.answers || []).map((ans, idx) => {
    const score = scoreMap[ans.responseKind] ?? 0.5;
    return {
      subject_id: idx + 1,
      normalized_score: score,
      label: scoreLabel(score),
    };
  });

  // Generate readable summary
  function generate_summary(assessment_id, subject_results) {
    let text = `AI Summary for Assessment ${assessment_id}:\n`;
    for (const r of subject_results) {
      text += `- Subject ${r.subject_id}: score=${r.normalized_score} (${r.label})\n`;
    }
    return text;
  }

  const summary = {
    summary_id: 1,
    assessment_id: session.assessmentId,
    summary: generate_summary(session.assessmentId, subject_results),
    recommendations: "Keep practicing and stay motivated.",
    other: "",
    model_used: "ollama-llama3.1",
    created_at: new Date(),
    version: 1,
  };

  res.json([summary]);
});

// --- API Documentation ---
app.get("/docs", (req, res) => {
  res.json({
    info: {
      title: "WB Mock API Documentation",
      version: "1.0.0",
      description: "API documentation for the mock server flow.",
    },
    routes: [
      {
        method: "POST",
        path: "/api/v1/auth/login",
        description: "Login with email and password. Returns JWT token.",
        body: { email: "string", password: "string" },
        response: { token: "string" },
      },
      {
        method: "GET",
        path: "/api/v1/themes",
        description: "Get available themes after login.",
        headers: { Authorization: "Bearer <token>" },
        response: "Array of themes from themes.json",
      },
      {
        method: "POST",
        path: "/api/v1/assessment/start",
        description: "Start assessment by selecting a theme.",
        headers: { Authorization: "Bearer <token>" },
        body: { themeId: "number" },
        response: { assessmentId: "number" },
      },
      {
        method: "GET",
        path: "/api/v1/questions",
        description: "Get survey questions for selected theme.",
        headers: { Authorization: "Bearer <token>" },
        response: "Survey questions from relevant JSON file",
      },
      {
        method: "POST",
        path: "/api/v1/assessment/answer",
        description: "Submit answers for the survey questions.",
        headers: { Authorization: "Bearer <token>" },
        body: {
          answers: [
            {
              questionId: "number",
              responseKind: "string",
            },
          ],
        },
        response: { message: "Answers saved" },
      },
      {
        method: "POST",
        path: "/api/v1/assessment/complete",
        description: "Mark the survey as completed.",
        headers: { Authorization: "Bearer <token>" },
        response: { message: "Assessment marked as completed" },
      },
      {
        method: "GET",
        path: "/api/v1/ai_summaries",
        description: "Get AI summary for the completed assessment.",
        headers: { Authorization: "Bearer <token>" },
        response: "AI summary object",
      },
    ],
  });
});

// --- Error Handling ---
app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({ error: "Internal Server Error" });
});

app.listen(PORT, () => {
  console.log(`Mock server running on port ${PORT}`);
});
