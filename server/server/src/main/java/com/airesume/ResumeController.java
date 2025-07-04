package com.airesume;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.CrossOrigin;

import java.io.InputStream;
import java.io.IOException;
import java.util.*;
import java.util.regex.Pattern;
import java.util.regex.Matcher;
import java.util.Map;
import java.util.HashMap;
import java.util.stream.Collectors;
import okhttp3.OkHttpClient;
import okhttp3.Request;
import okhttp3.Response;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.JsonNode;
import com.itextpdf.kernel.pdf.PdfDocument;
import com.itextpdf.kernel.pdf.PdfWriter;
import com.itextpdf.layout.Document;
import com.itextpdf.layout.element.Paragraph;
import com.itextpdf.layout.element.Text;
import org.springframework.http.HttpStatus;
import com.itextpdf.io.font.constants.StandardFonts;
import com.itextpdf.kernel.font.PdfFont;
import com.itextpdf.kernel.font.PdfFontFactory;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import java.io.ByteArrayOutputStream;

import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.text.PDFTextStripper;
import org.docx4j.openpackaging.packages.WordprocessingMLPackage;
import org.docx4j.openpackaging.parts.WordprocessingML.MainDocumentPart;
import org.apache.commons.text.StringEscapeUtils;
import org.apache.commons.exec.CommandLine;
import org.apache.commons.exec.DefaultExecutor;
import org.apache.commons.exec.PumpStreamHandler;
import java.io.File;
import java.io.FileWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

@RestController
@RequestMapping("/api")
@CrossOrigin(origins = "http://localhost:5173")
public class ResumeController {

    @PostMapping("/upload-resume")
    public ResponseEntity<?> uploadResume(@RequestParam("file") MultipartFile file) {
        String text = extractText(file);
        return ResponseEntity.ok().body(text);
    }

    @PostMapping("/upload-jd")
    public ResponseEntity<?> uploadJD(@RequestParam("file") MultipartFile file) {
        String text = extractText(file);
        return ResponseEntity.ok().body(text);
    }

    @PostMapping("/match")
    public ResponseEntity<?> matchResume(@RequestBody Map<String, String> request) {
        String resumeText = request.get("resumeText");
        String jdText = request.get("jdText");
        
        if (resumeText == null || jdText == null) {
            return ResponseEntity.badRequest().body("Resume text and JD text are required");
        }
        
        Map<String, Object> result = calculateMatch(resumeText, jdText);
        return ResponseEntity.ok().body(result);
    }

    @PostMapping("/rewrite")
    public ResponseEntity<Map<String, Object>> rewriteResume(@RequestBody Map<String, String> request) {
        try {
            String resumeText = request.get("resumeText");
            String jobDescription = request.get("jobDescription");
            
            // Extract skills from job description
            List<String> jobSkills = extractSkills(jobDescription);
            
            // Split resume into bullet points
            String[] bulletPoints = resumeText.split("\\n");
            List<Map<String, String>> rewrittenBullets = new ArrayList<>();
            
            for (String bullet : bulletPoints) {
                if (bullet.trim().isEmpty()) continue;
                
                String rewritten = rewriteBulletPoint(bullet, jobSkills);
                Map<String, String> bulletData = new HashMap<>();
                bulletData.put("original", bullet.trim());
                bulletData.put("rewritten", rewritten);
                rewrittenBullets.add(bulletData);
            }
            
            Map<String, Object> result = new HashMap<>();
            result.put("rewrittenBullets", rewrittenBullets);
            result.put("jobSkills", jobSkills);
            
            return ResponseEntity.ok(result);
        } catch (Exception e) {
            Map<String, Object> error = new HashMap<>();
            error.put("error", "Failed to rewrite resume: " + e.getMessage());
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(error);
        }
    }

    @PostMapping("/generate-pdf")
    public ResponseEntity<ByteArrayResource> generatePDF(@RequestBody Map<String, Object> request) {
        try {
            String resumeText = (String) request.get("resumeText");
            String fileName = (String) request.getOrDefault("fileName", "resume.pdf");
            
            ByteArrayOutputStream baos = new ByteArrayOutputStream();
            PdfWriter writer = new PdfWriter(baos);
            PdfDocument pdf = new PdfDocument(writer);
            Document document = new Document(pdf);
            
            // Set up fonts
            PdfFont font = PdfFontFactory.createFont(StandardFonts.HELVETICA);
            PdfFont boldFont = PdfFontFactory.createFont(StandardFonts.HELVETICA_BOLD);
            
            // Add title
            Paragraph title = new Paragraph("Professional Resume")
                .setFont(boldFont)
                .setFontSize(24)
                .setMarginBottom(20);
            document.add(title);
            
            // Add content
            String[] lines = resumeText.split("\\n");
            for (String line : lines) {
                if (line.trim().isEmpty()) {
                    document.add(new Paragraph(""));
                } else {
                    Paragraph paragraph = new Paragraph(line.trim())
                        .setFont(font)
                        .setFontSize(12)
                        .setMarginBottom(5);
                    document.add(paragraph);
                }
            }
            
            document.close();
            
            ByteArrayResource resource = new ByteArrayResource(baos.toByteArray());
            
            HttpHeaders headers = new HttpHeaders();
            headers.add(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=\"" + fileName + "\"");
            
            return ResponseEntity.ok()
                .headers(headers)
                .contentType(MediaType.APPLICATION_PDF)
                .body(resource);
                
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
        }
    }

    @PostMapping("/generate-cover-letter")
    public ResponseEntity<Map<String, String>> generateCoverLetter(@RequestBody Map<String, String> request) {
        try {
            String resumeSummary = request.getOrDefault("resumeSummary", "");
            String jobDescription = request.getOrDefault("jobDescription", "");
            String apiKey = System.getenv("OPENAI_API_KEY");
            if (apiKey == null) {
                return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(Map.of("error", "OpenAI API key not set"));
            }
            OkHttpClient client = new OkHttpClient();
            ObjectMapper mapper = new ObjectMapper();
            String prompt = "Write a concise, customized cover letter based on this job description and resume summary:\n" +
                jobDescription + "\n" + resumeSummary + "\nUse a confident and professional tone.";
            Map<String, Object> requestBody = new HashMap<>();
            requestBody.put("model", "gpt-3.5-turbo");
            List<Map<String, String>> messages = new ArrayList<>();
            messages.add(Map.of("role", "system", "content", "You are a professional career assistant."));
            messages.add(Map.of("role", "user", "content", prompt));
            requestBody.put("messages", messages);
            requestBody.put("max_tokens", 400);
            requestBody.put("temperature", 0.7);
            String jsonBody = mapper.writeValueAsString(requestBody);
            okhttp3.RequestBody body = okhttp3.RequestBody.create(jsonBody, okhttp3.MediaType.get("application/json"));
            Request gptRequest = new Request.Builder()
                .url("https://api.openai.com/v1/chat/completions")
                .addHeader("Authorization", "Bearer " + apiKey)
                .addHeader("Content-Type", "application/json")
                .post(body)
                .build();
            try (Response response = client.newCall(gptRequest).execute()) {
                if (response.isSuccessful() && response.body() != null) {
                    String responseBody = response.body().string();
                    JsonNode jsonResponse = mapper.readTree(responseBody);
                    if (jsonResponse.has("choices") && jsonResponse.get("choices").isArray() && jsonResponse.get("choices").size() > 0) {
                        String coverLetter = jsonResponse.get("choices").get(0).get("message").get("content").asText();
                        return ResponseEntity.ok(Map.of("coverLetter", coverLetter.trim()));
                    }
                }
            }
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(Map.of("error", "Failed to generate cover letter"));
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/generate-latex-resume")
    public ResponseEntity<Map<String, String>> generateLatexResume(@RequestBody Map<String, Object> request) {
        try {
            String resumeText = (String) request.get("resumeText");
            String jobDescription = (String) request.get("jobDescription");
            String fileName = (String) request.getOrDefault("fileName", "resume.tex");
            
            // First, rewrite the resume using AI if job description is provided
            String rewrittenResumeText = resumeText;
            if (jobDescription != null && !jobDescription.trim().isEmpty()) {
                rewrittenResumeText = rewriteResumeWithAI(resumeText, jobDescription);
            }
            
            // Parse the rewritten resume into sections
            Map<String, String> sections = parseResumeSections(rewrittenResumeText);
            
            // Generate professional LaTeX content
            String latexContent = generateProfessionalLatexContent(sections);
            
            Map<String, String> result = new HashMap<>();
            result.put("latexContent", latexContent);
            result.put("fileName", fileName);
            result.put("rewrittenResume", rewrittenResumeText);
            
            return ResponseEntity.ok(result);
        } catch (Exception e) {
            Map<String, String> error = new HashMap<>();
            error.put("error", "Failed to generate LaTeX resume: " + e.getMessage());
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(error);
        }
    }

    @PostMapping("/generate-latex-pdf")
    public ResponseEntity<ByteArrayResource> generateLatexPDF(@RequestBody Map<String, Object> request) {
        try {
            String resumeText = (String) request.get("resumeText");
            String jobDescription = (String) request.get("jobDescription");
            String fileName = (String) request.getOrDefault("fileName", "resume.pdf");
            
            // First, rewrite the resume using AI if job description is provided
            String rewrittenResumeText = resumeText;
            if (jobDescription != null && !jobDescription.trim().isEmpty()) {
                rewrittenResumeText = rewriteResumeWithAI(resumeText, jobDescription);
            }
            
            // Parse the rewritten resume into sections
            Map<String, String> sections = parseResumeSections(rewrittenResumeText);
            
            // Generate professional LaTeX content
            String latexContent = generateProfessionalLatexContent(sections);
            
            // Create temporary directory and files
            String tempDir = System.getProperty("java.io.tmpdir");
            String uniqueId = UUID.randomUUID().toString();
            Path workDir = Paths.get(tempDir, "latex_" + uniqueId);
            Files.createDirectories(workDir);
            
            // Write LaTeX content to file
            Path texFile = workDir.resolve("resume.tex");
            try (FileWriter writer = new FileWriter(texFile.toFile())) {
                writer.write(latexContent);
            }
            
            // Compile LaTeX to PDF using pdflatex
            CommandLine cmdLine = new CommandLine("/Library/TeX/texbin/pdflatex");
            cmdLine.addArgument("-interaction=nonstopmode");
            cmdLine.addArgument("-output-directory=" + workDir.toString());
            cmdLine.addArgument(texFile.toString());
            
            DefaultExecutor executor = new DefaultExecutor();
            executor.setWorkingDirectory(workDir.toFile());
            
            // Capture output
            ByteArrayOutputStream outputStream = new ByteArrayOutputStream();
            PumpStreamHandler streamHandler = new PumpStreamHandler(outputStream);
            executor.setStreamHandler(streamHandler);
            
            try {
                executor.execute(cmdLine);
            } catch (Exception e) {
                // Continue even if there are warnings
                System.out.println("LaTeX compilation warnings: " + e.getMessage());
            }
            
            // Read the generated PDF
            Path pdfFile = workDir.resolve("resume.pdf");
            if (!Files.exists(pdfFile)) {
                throw new RuntimeException("PDF generation failed");
            }
            
            byte[] pdfBytes = Files.readAllBytes(pdfFile);
            
            // Clean up temporary files
            try {
                Files.walk(workDir)
                    .sorted((a, b) -> b.compareTo(a))
                    .forEach(path -> {
                        try {
                            Files.deleteIfExists(path);
                        } catch (Exception e) {
                            // Ignore cleanup errors
                        }
                    });
            } catch (Exception e) {
                // Ignore cleanup errors
            }
            
            ByteArrayResource resource = new ByteArrayResource(pdfBytes);
            
            HttpHeaders headers = new HttpHeaders();
            headers.add(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=\"" + fileName + "\"");
            
            return ResponseEntity.ok()
                .headers(headers)
                .contentType(MediaType.APPLICATION_PDF)
                .body(resource);
                
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).build();
        }
    }

    private String rewriteResumeWithAI(String resumeText, String jobDescription) {
        try {
            String apiKey = System.getenv("OPENAI_API_KEY");
            if (apiKey == null) {
                return resumeText; // Return original if no API key
            }
            
            OkHttpClient client = new OkHttpClient();
            ObjectMapper mapper = new ObjectMapper();
            
            String prompt = "You are a professional resume expert. Rewrite the following resume to better match the job requirements while maintaining a professional and concise tone. Focus on using relevant keywords and action verbs. Keep the same structure but improve the content:\n\nJob Description:\n" + jobDescription + "\n\nResume:\n" + resumeText;
            
            Map<String, Object> requestBody = new HashMap<>();
            requestBody.put("model", "gpt-3.5-turbo");
            
            List<Map<String, String>> messages = new ArrayList<>();
            Map<String, String> systemMessage = new HashMap<>();
            systemMessage.put("role", "system");
            systemMessage.put("content", "You are a professional resume expert. Rewrite resumes to be more impactful and relevant to specific job descriptions while maintaining professional formatting.");
            
            Map<String, String> userMessage = new HashMap<>();
            userMessage.put("role", "user");
            userMessage.put("content", prompt);
            
            messages.add(systemMessage);
            messages.add(userMessage);
            requestBody.put("messages", messages);
            requestBody.put("max_tokens", 1000);
            requestBody.put("temperature", 0.7);
            
            String jsonBody = mapper.writeValueAsString(requestBody);
            
            okhttp3.RequestBody body = okhttp3.RequestBody.create(jsonBody, okhttp3.MediaType.get("application/json"));
            Request request = new Request.Builder()
                .url("https://api.openai.com/v1/chat/completions")
                .addHeader("Authorization", "Bearer " + apiKey)
                .addHeader("Content-Type", "application/json")
                .post(body)
                .build();
            
            try (Response response = client.newCall(request).execute()) {
                if (response.isSuccessful() && response.body() != null) {
                    String responseBody = response.body().string();
                    JsonNode jsonResponse = mapper.readTree(responseBody);
                    
                    if (jsonResponse.has("choices") && jsonResponse.get("choices").isArray() && 
                        jsonResponse.get("choices").size() > 0) {
                        String rewritten = jsonResponse.get("choices").get(0)
                            .get("message").get("content").asText();
                        return rewritten.trim();
                    }
                }
            }
            
            return resumeText; // Return original if API call fails
            
        } catch (Exception e) {
            return resumeText; // Return original on any error
        }
    }

    private String generateProfessionalLatexContent(Map<String, String> sections) {
        StringBuilder latex = new StringBuilder();
        
        // Professional LaTeX document header
        latex.append("\\documentclass[letterpaper,11pt]{article}\n\n");
        latex.append("\\usepackage{latexsym}\n");
        latex.append("\\usepackage[empty]{fullpage}\n");
        latex.append("\\usepackage{titlesec}\n");
        latex.append("\\usepackage{marvosym}\n");
        latex.append("\\usepackage[usenames,dvipsnames]{color}\n");
        latex.append("\\usepackage{verbatim}\n");
        latex.append("\\usepackage{enumitem}\n");
        latex.append("\\usepackage[hidelinks]{hyperref}\n");
        latex.append("\\usepackage{fancyhdr}\n");
        latex.append("\\usepackage[english]{babel}\n");
        latex.append("\\usepackage{tabularx}\n\n");
        
        // Page setup
        latex.append("\\pagestyle{fancy}\n");
        latex.append("\\fancyhf{}\n");
        latex.append("\\fancyfoot{}\n");
        latex.append("\\renewcommand{\\headrulewidth}{0pt}\n");
        latex.append("\\renewcommand{\\footrulewidth}{0pt}\n\n");
        
        // Margins
        latex.append("\\addtolength{\\oddsidemargin}{-0.5in}\n");
        latex.append("\\addtolength{\\evensidemargin}{-0.5in}\n");
        latex.append("\\addtolength{\\textwidth}{1in}\n");
        latex.append("\\addtolength{\\topmargin}{-.5in}\n");
        latex.append("\\addtolength{\\textheight}{1.0in}\n\n");
        
        latex.append("\\urlstyle{same}\n");
        latex.append("\\raggedbottom\n");
        latex.append("\\raggedright\n");
        latex.append("\\setlength{\\tabcolsep}{0in}\n\n");
        
        // Section formatting
        latex.append("\\titleformat{\\section}{\n");
        latex.append("  \\vspace{-4pt}\\scshape\\raggedright\\large\n");
        latex.append("}{}{0em}{}[\\color{black}\\titlerule \\vspace{-5pt}]\n\n");
        
        // Custom commands
        latex.append("\\newcommand{\\resumeItem}[1]{\n");
        latex.append("  \\item\\small{\n");
        latex.append("    {#1 \\vspace{-2pt}}\n");
        latex.append("  }\n");
        latex.append("}\n\n");
        
        latex.append("\\newcommand{\\resumeSubheading}[4]{\n");
        latex.append("  \\vspace{-2pt}\\item\n");
        latex.append("    \\begin{tabular*}{0.97\\textwidth}[t]{l@{\\extracolsep{\\fill}}r}\n");
        latex.append("      \\textbf{#1} & #2 \\\\\n");
        latex.append("      \\textit{\\small#3} & \\textit{\\small #4} \\\\\n");
        latex.append("    \\end{tabular*}\\vspace{-7pt}\n");
        latex.append("}\n\n");
        
        latex.append("\\newcommand{\\resumeProjectHeading}[2]{\n");
        latex.append("    \\item\n");
        latex.append("    \\begin{tabular*}{0.97\\textwidth}{l@{\\extracolsep{\\fill}}r}\n");
        latex.append("      \\small#1 & #2 \\\\\n");
        latex.append("    \\end{tabular*}\\vspace{-7pt}\n");
        latex.append("}\n\n");
        
        latex.append("\\renewcommand\\labelitemii{$\\vcenter{\\hbox{\\tiny$\\bullet$}}$}\n\n");
        
        latex.append("\\newcommand{\\resumeSubHeadingListStart}{\\begin{itemize}[leftmargin=0.15in, label={}]}\n");
        latex.append("\\newcommand{\\resumeSubHeadingListEnd}{\\end{itemize}}\n");
        latex.append("\\newcommand{\\resumeItemListStart}{\\begin{itemize}}\n");
        latex.append("\\newcommand{\\resumeItemListEnd}{\\end{itemize}\\vspace{-5pt}}\n\n");
        
        // Document begin
        latex.append("\\begin{document}\n\n");
        
        // Header section
        String name = extractName(sections.getOrDefault("summary", ""));
        String contact = extractContact(sections.getOrDefault("summary", ""));
        
        latex.append("\\begin{center}\n");
        latex.append("    \\textbf{\\Huge \\scshape ").append(escapeLatex(name)).append("} \\\\ \\vspace{1pt}\n");
        latex.append("    \\small ").append(escapeLatex(contact)).append("\n");
        latex.append("\\end{center}\n\n");
        
        // Education section
        if (sections.containsKey("education")) {
            latex.append("\\section{Education}\n");
            latex.append("  \\resumeSubHeadingListStart\n");
            String[] educationLines = sections.get("education").split("\\n");
            for (String edu : educationLines) {
                if (edu.trim().isEmpty()) continue;
                latex.append("    \\resumeSubheading\n");
                latex.append("      {").append(escapeLatex(edu.trim())).append("}{}\n");
                latex.append("      {}{}\n");
            }
            latex.append("  \\resumeSubHeadingListEnd\n\n");
        }
        
        // Experience section
        if (sections.containsKey("experience")) {
            latex.append("\\section{Experience}\n");
            latex.append("  \\resumeSubHeadingListStart\n");
            String[] experiences = sections.get("experience").split("\\n");
            for (String exp : experiences) {
                if (exp.trim().isEmpty()) continue;
                latex.append("    \\resumeSubheading\n");
                latex.append("      {").append(escapeLatex(extractJobTitle(exp))).append("}{}\n");
                latex.append("      {").append(escapeLatex(extractCompany(exp))).append("}{}\n");
                latex.append("      \\resumeItemListStart\n");
                latex.append("        \\resumeItem{").append(escapeLatex(exp.trim())).append("}\n");
                latex.append("      \\resumeItemListEnd\n");
            }
            latex.append("  \\resumeSubHeadingListEnd\n\n");
        }
        
        // Projects section
        if (sections.containsKey("projects")) {
            latex.append("\\section{Projects}\n");
            latex.append("    \\resumeSubHeadingListStart\n");
            String[] projects = sections.get("projects").split("\\n");
            for (String project : projects) {
                if (project.trim().isEmpty()) continue;
                latex.append("      \\resumeProjectHeading\n");
                latex.append("        {\\textbf{").append(escapeLatex(extractProjectTitle(project))).append("} $|$ \\emph{").append(escapeLatex(extractProjectTech(project))).append("}}{}\n");
                latex.append("        \\resumeItemListStart\n");
                latex.append("          \\resumeItem{").append(escapeLatex(project.trim())).append("}\n");
                latex.append("        \\resumeItemListEnd\n");
            }
            latex.append("    \\resumeSubHeadingListEnd\n\n");
        }
        
        // Skills section
        if (sections.containsKey("skills")) {
            latex.append("\\section{Technical Skills}\n");
            latex.append(" \\begin{itemize}[leftmargin=0.15in, label={}]\n");
            latex.append("    \\small{\\item{\n");
            String[] skills = sections.get("skills").split("\\n");
            for (String skill : skills) {
                if (skill.trim().isEmpty()) continue;
                latex.append("     \\textbf{").append(escapeLatex(extractSkillCategory(skill))).append("}{: ").append(escapeLatex(skill.trim())).append("} \\\\\n");
            }
            latex.append("    }}\n");
            latex.append(" \\end{itemize}\n\n");
        }
        
        // Document end
        latex.append("\\end{document}");
        
        return latex.toString();
    }

    private String extractName(String text) {
        String[] lines = text.split("\\n");
        for (String line : lines) {
            if (line.trim().isEmpty()) continue;
            // Look for a line that seems like a name (not too long, no special characters)
            if (line.length() < 50 && !line.contains("|") && !line.contains("@") && !line.contains("http")) {
                return line.trim();
            }
        }
        return "Professional Resume";
    }

    private String extractContact(String text) {
        String[] lines = text.split("\\n");
        for (String line : lines) {
            if (line.contains("|") || line.contains("@") || line.contains("http")) {
                return line.trim();
            }
        }
        return "";
    }

    private String extractJobTitle(String text) {
        // Simple extraction - take first few words
        String[] words = text.split("\\s+");
        if (words.length >= 2) {
            return words[0] + " " + words[1];
        }
        return "Software Developer";
    }

    private String extractCompany(String text) {
        // Look for company names after job titles
        if (text.contains("at") || text.contains("with")) {
            String[] parts = text.split("\\s+(at|with)\\s+");
            if (parts.length > 1) {
                return parts[1].split("\\s+")[0];
            }
        }
        return "Company";
    }

    private String extractProjectTitle(String text) {
        // Extract project name before the pipe
        if (text.contains("|")) {
            return text.split("\\|")[0].trim();
        }
        return "Project";
    }

    private String extractProjectTech(String text) {
        // Extract technologies after the pipe
        if (text.contains("|")) {
            String[] parts = text.split("\\|");
            if (parts.length > 1) {
                return parts[1].trim();
            }
        }
        return "Technologies";
    }

    private String extractSkillCategory(String text) {
        // Extract skill category before the colon
        if (text.contains(":")) {
            return text.split(":")[0].trim();
        }
        return "Skills";
    }

    private Map<String, String> parseResumeSections(String resumeText) {
        Map<String, String> sections = new HashMap<>();
        String[] lines = resumeText.split("\\n");
        
        String currentSection = "summary";
        StringBuilder currentContent = new StringBuilder();
        
        for (String line : lines) {
            String trimmedLine = line.trim();
            if (trimmedLine.isEmpty()) continue;
            
            // Detect section headers
            String lowerLine = trimmedLine.toLowerCase();
            if (lowerLine.contains("experience") || lowerLine.contains("work") || lowerLine.contains("employment")) {
                if (currentContent.length() > 0) {
                    sections.put(currentSection, currentContent.toString().trim());
                }
                currentSection = "experience";
                currentContent = new StringBuilder();
            } else if (lowerLine.contains("education") || lowerLine.contains("degree") || lowerLine.contains("university")) {
                if (currentContent.length() > 0) {
                    sections.put(currentSection, currentContent.toString().trim());
                }
                currentSection = "education";
                currentContent = new StringBuilder();
            } else if (lowerLine.contains("skill") || lowerLine.contains("technology") || lowerLine.contains("programming")) {
                if (currentContent.length() > 0) {
                    sections.put(currentSection, currentContent.toString().trim());
                }
                currentSection = "skills";
                currentContent = new StringBuilder();
            } else if (lowerLine.contains("project") || lowerLine.contains("portfolio")) {
                if (currentContent.length() > 0) {
                    sections.put(currentSection, currentContent.toString().trim());
                }
                currentSection = "projects";
                currentContent = new StringBuilder();
            } else {
                currentContent.append(line).append("\\n");
            }
        }
        
        // Add the last section
        if (currentContent.length() > 0) {
            sections.put(currentSection, currentContent.toString().trim());
        }
        
        return sections;
    }

    private String escapeLatex(String text) {
        if (text == null) return "";
        return StringEscapeUtils.escapeJava(text)
            .replace("\\", "\\\\")
            .replace("{", "\\{")
            .replace("}", "\\}")
            .replace("$", "\\$")
            .replace("&", "\\&")
            .replace("#", "\\#")
            .replace("^", "\\^{}")
            .replace("_", "\\_")
            .replace("~", "\\~{}")
            .replace("%", "\\%");
    }

    private Map<String, Object> calculateMatch(String resumeText, String jdText) {
        try {
            // Call AI service for comprehensive analysis
            OkHttpClient client = new OkHttpClient();
            ObjectMapper mapper = new ObjectMapper();
            
            // Prepare request for AI service
            Map<String, String> aiRequest = new HashMap<>();
            aiRequest.put("resume_text", resumeText);
            aiRequest.put("jd_text", jdText);
            
            String jsonBody = mapper.writeValueAsString(aiRequest);
            okhttp3.RequestBody body = okhttp3.RequestBody.create(jsonBody, okhttp3.MediaType.get("application/json"));
            
            Request aiServiceRequest = new Request.Builder()
                .url("http://localhost:8000/comprehensive-ats-analysis")
                .addHeader("Content-Type", "application/json")
                .post(body)
                .build();
            
            try (Response response = client.newCall(aiServiceRequest).execute()) {
                if (response.isSuccessful() && response.body() != null) {
                    String responseBody = response.body().string();
                    JsonNode aiResponse = mapper.readTree(responseBody);
                    
                    // Handle both old and new response formats
                    JsonNode data = aiResponse.has("data") ? aiResponse.get("data") : aiResponse;
                    
                    // Extract ATS score from new comprehensive format
                    double atsScore = 0.0;
                    if (aiResponse.has("overall_ats_score")) {
                        atsScore = aiResponse.get("overall_ats_score").asDouble();
                    } else if (data.has("ats_score")) {
                        atsScore = data.get("ats_score").asDouble();
                    }
                    
                    // Extract breakdown from new comprehensive format
                    JsonNode breakdown = null;
                    if (aiResponse.has("similarity_analysis") && aiResponse.get("similarity_analysis").has("breakdown")) {
                        breakdown = aiResponse.get("similarity_analysis").get("breakdown");
                    } else if (data.has("breakdown")) {
                        breakdown = data.get("breakdown");
                    }
                    
                    // Extract skills from the new comprehensive format
                    JsonNode analysis = data.has("analysis") ? data.get("analysis") : null;
                    JsonNode extractedSkills = (analysis != null && analysis.has("extracted_skills")) ? analysis.get("extracted_skills") : null;
                    
                    // Extract section matching data
                    JsonNode sectionMatching = null;
                    if (aiResponse.has("section_analysis")) {
                        sectionMatching = aiResponse.get("section_analysis");
                    } else if (analysis != null && analysis.has("section_matching")) {
                        sectionMatching = analysis.get("section_matching");
                    }
                        
                        Set<String> matchingSkills = new HashSet<>();
                        Set<String> missingSkills = new HashSet<>();
                        Set<String> resumeSkills = new HashSet<>();
                        Set<String> jdSkills = new HashSet<>();
                        
                        // Extract skills from the extracted_skills data with null checks
                        if (extractedSkills != null && extractedSkills.has("resume_skills")) {
                            JsonNode resumeSkillsArray = extractedSkills.get("resume_skills");
                            if (resumeSkillsArray != null && resumeSkillsArray.isArray()) {
                                resumeSkillsArray.forEach(skill -> resumeSkills.add(skill.asText()));
                            }
                        }
                        
                        if (extractedSkills != null && extractedSkills.has("job_skills")) {
                            JsonNode jdSkillsArray = extractedSkills.get("job_skills");
                            if (jdSkillsArray != null && jdSkillsArray.isArray()) {
                                jdSkillsArray.forEach(skill -> jdSkills.add(skill.asText()));
                            }
                        }
                        
                        if (extractedSkills != null && extractedSkills.has("matching_skills")) {
                            JsonNode matchingSkillsArray = extractedSkills.get("matching_skills");
                            if (matchingSkillsArray != null && matchingSkillsArray.isArray()) {
                                matchingSkillsArray.forEach(skill -> matchingSkills.add(skill.asText()));
                            }
                        }
                        
                        if (extractedSkills != null && extractedSkills.has("missing_skills")) {
                            JsonNode missingSkillsArray = extractedSkills.get("missing_skills");
                            if (missingSkillsArray != null && missingSkillsArray.isArray()) {
                                missingSkillsArray.forEach(skill -> missingSkills.add(skill.asText()));
                            }
                        }
                        
                        // Generate recommendations
                        List<String> recommendations = generateRecommendations(matchingSkills, missingSkills, atsScore);
                        
                        // Extract section analysis
                        Map<String, Object> sectionAnalysis = new HashMap<>();
                        if (sectionMatching != null && sectionMatching.has("section_analysis")) {
                            JsonNode sections = sectionMatching.get("section_analysis");
                            sections.fieldNames().forEachRemaining(sectionName -> {
                                JsonNode section = sections.get(sectionName);
                                Map<String, Object> sectionData = new HashMap<>();
                                sectionData.put("score", section.get("score").asDouble());
                                sectionData.put("matched_skills", mapper.convertValue(section.get("matched_skills"), List.class));
                                sectionData.put("missing_skills", mapper.convertValue(section.get("missing_skills"), List.class));
                                sectionData.put("coverage", section.get("coverage").asDouble());
                                sectionData.put("recommendations", mapper.convertValue(section.get("recommendations"), List.class));
                                if (section.has("bullet_count")) {
                                    sectionData.put("bullet_count", section.get("bullet_count").asInt());
                                    sectionData.put("average_bullet_score", section.get("average_bullet_score").asDouble());
                                }
                                sectionAnalysis.put(sectionName, sectionData);
                            });
                        }
                        
                        Map<String, Object> result = new HashMap<>();
                        result.put("score", Math.round(atsScore * 100.0) / 100.0);
                        result.put("matchingSkills", new ArrayList<>(matchingSkills));
                        result.put("missingSkills", new ArrayList<>(missingSkills));
                        result.put("recommendations", recommendations);
                        result.put("resumeSkills", new ArrayList<>(resumeSkills));
                        result.put("jdSkills", new ArrayList<>(jdSkills));
                        // Create breakdown with null checks
                        Map<String, Double> breakdownMap = new HashMap<>();
                        if (breakdown != null) {
                            breakdownMap.put("skills_match", breakdown.has("skills_match") ? breakdown.get("skills_match").asDouble() : 0.0);
                            breakdownMap.put("experience_relevance", breakdown.has("experience_relevance") ? breakdown.get("experience_relevance").asDouble() : 0.0);
                            breakdownMap.put("phrasing_match", breakdown.has("phrasing_match") ? breakdown.get("phrasing_match").asDouble() : 0.0);
                        } else {
                            breakdownMap.put("skills_match", 0.0);
                            breakdownMap.put("experience_relevance", 0.0);
                            breakdownMap.put("phrasing_match", 0.0);
                        }
                        result.put("breakdown", breakdownMap);
                        result.put("sectionAnalysis", sectionAnalysis);
                        result.put("ai_analysis", data);
                        
                        return result;
                    }
                }
            }
        } catch (Exception e) {
            // Fallback to original method if AI service fails
            System.err.println("AI service failed, using fallback: " + e.getMessage());
        }
        
        // Fallback to original simple matching
        Map<String, Object> result = new HashMap<>();
        
        // Extract skills dynamically from JD first
        Set<String> jdSkills = extractSkillsFromText(jdText.toLowerCase());
        Set<String> resumeSkills = extractSkillsFromText(resumeText.toLowerCase());
        
        // Calculate matching skills
        Set<String> matchingSkills = new HashSet<>(resumeSkills);
        matchingSkills.retainAll(jdSkills);
        
        // Calculate missing skills
        Set<String> missingSkills = new HashSet<>(jdSkills);
        missingSkills.removeAll(resumeSkills);
        
        // Calculate score (matching skills / total JD skills * 100)
        double score = jdSkills.isEmpty() ? 0 : (double) matchingSkills.size() / jdSkills.size() * 100;
        
        // Additional analysis
        int resumeWordCount = resumeText.split("\\s+").length;
        int jdWordCount = jdText.split("\\s+").length;
        
        result.put("score", Math.round(score * 100.0) / 100.0);
        result.put("matchingSkills", new ArrayList<>(matchingSkills));
        result.put("missingSkills", new ArrayList<>(missingSkills));
        result.put("resumeSkills", new ArrayList<>(resumeSkills));
        result.put("jdSkills", new ArrayList<>(jdSkills));
        result.put("resumeWordCount", resumeWordCount);
        result.put("jdWordCount", jdWordCount);
        result.put("recommendations", generateRecommendations(matchingSkills, missingSkills, score));
        result.put("breakdown", Map.of(
            "skills_match", score,
            "experience_relevance", score,
            "phrasing_match", score
        ));
        
        return result;
    }

    private Set<String> extractSkillsFromText(String text) {
        Set<String> skills = new HashSet<>();
        
        // Extract technical terms and skills using NLP-like patterns
        // Look for capitalized technical terms, programming languages, tools, etc.
        
        // 1. Extract capitalized technical terms (likely skills)
        Pattern techPattern = Pattern.compile("\\b[A-Z][a-zA-Z0-9]+(?:\\s+[A-Z][a-zA-Z0-9]+)*\\b");
        java.util.regex.Matcher techMatcher = techPattern.matcher(text);
        while (techMatcher.find()) {
            String term = techMatcher.group().toLowerCase();
            // Filter out common non-technical capitalized words
            if (!isCommonWord(term) && term.length() > 2) {
                skills.add(term);
            }
        }
        
        // 2. Extract programming languages and frameworks
        String[] programmingTerms = {
            "java", "python", "javascript", "typescript", "react", "angular", "vue", "node.js", "spring", "django",
            "flask", "express", "mongodb", "mysql", "postgresql", "redis", "docker", "kubernetes", "aws", "azure",
            "gcp", "git", "jenkins", "ci/cd", "agile", "scrum", "rest", "api", "graphql", "microservices",
            "machine learning", "ai", "data science", "sql", "nosql", "html", "css", "bootstrap", "tailwind",
            "jquery", "ajax", "json", "xml", "soap", "oauth", "jwt", "oauth2", "ldap", "saml", "oauth2.0",
            "php", "ruby", "go", "rust", "c++", "c#", "swift", "kotlin", "scala", "r", "matlab", "tensorflow",
            "pytorch", "scikit-learn", "pandas", "numpy", "spark", "hadoop", "elasticsearch", "kafka", "rabbitmq"
        };
        
        for (String term : programmingTerms) {
            if (text.contains(term)) {
                skills.add(term);
            }
        }
        
        // 3. Extract years of experience patterns
        Pattern experiencePattern = Pattern.compile("(\\d+)\\s*(?:years?|yrs?)\\s*(?:of\\s*)?experience", Pattern.CASE_INSENSITIVE);
        java.util.regex.Matcher expMatcher = experiencePattern.matcher(text);
        while (expMatcher.find()) {
            skills.add(expMatcher.group(1) + " years experience");
        }
        
        // 4. Extract degree requirements
        Pattern degreePattern = Pattern.compile("\\b(bachelor|master|phd|bachelor's|master's|doctorate)\\b", Pattern.CASE_INSENSITIVE);
        java.util.regex.Matcher degreeMatcher = degreePattern.matcher(text);
        while (degreeMatcher.find()) {
            skills.add(degreeMatcher.group().toLowerCase() + " degree");
        }
        
        // 5. Extract certifications
        Pattern certPattern = Pattern.compile("\\b(certified|certification|cert)\\b", Pattern.CASE_INSENSITIVE);
        java.util.regex.Matcher certMatcher = certPattern.matcher(text);
        while (certMatcher.find()) {
            skills.add("certification");
        }
        
        return skills;
    }
    
    private boolean isCommonWord(String word) {
        Set<String> commonWords = new HashSet<>(Arrays.asList(
            "the", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by", "is", "are", "was", "were",
            "be", "been", "being", "have", "has", "had", "do", "does", "did", "will", "would", "could", "should",
            "may", "might", "must", "can", "shall", "this", "that", "these", "those", "i", "you", "he", "she", "it",
            "we", "they", "me", "him", "her", "us", "them", "my", "your", "his", "her", "its", "our", "their",
            "mine", "yours", "hers", "ours", "theirs", "a", "an", "as", "if", "then", "else", "when", "where",
            "why", "how", "all", "any", "both", "each", "few", "more", "most", "other", "some", "such", "no",
            "nor", "not", "only", "own", "same", "so", "than", "too", "very", "just", "now", "here", "there",
            "up", "down", "out", "off", "over", "under", "again", "further", "then", "once", "here", "there",
            "when", "where", "why", "how", "all", "any", "both", "each", "few", "more", "most", "other", "some",
            "such", "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very", "just", "now"
        ));
        return commonWords.contains(word.toLowerCase());
    }

    private List<String> generateRecommendations(Set<String> matchingSkills, Set<String> missingSkills, double score) {
        List<String> recommendations = new ArrayList<>();
        
        if (score < 50) {
            recommendations.add("Consider adding more relevant skills to your resume");
        }
        
        if (!missingSkills.isEmpty()) {
            recommendations.add("Add these missing skills: " + String.join(", ", missingSkills));
        }
        
        if (matchingSkills.size() < 3) {
            recommendations.add("Highlight more technical skills in your resume");
        }
        
        if (score >= 80) {
            recommendations.add("Great match! Your resume aligns well with this position");
        }
        
        return recommendations;
    }

    private String extractText(MultipartFile file) {
        String filename = file.getOriginalFilename();
        if (filename == null) return "No filename";
        try {
            if (filename.endsWith(".pdf")) {
                try (InputStream is = file.getInputStream(); PDDocument doc = PDDocument.load(is)) {
                    PDFTextStripper stripper = new PDFTextStripper();
                    return stripper.getText(doc);
                }
            } else if (filename.endsWith(".docx")) {
                try (InputStream is = file.getInputStream()) {
                    WordprocessingMLPackage wordMLPackage = WordprocessingMLPackage.load(is);
                    MainDocumentPart mainDocPart = wordMLPackage.getMainDocumentPart();
                    return mainDocPart.getContent().toString();
                }
            } else if (filename.endsWith(".txt")) {
                return new String(file.getBytes());
            } else {
                return "Unsupported file type: " + filename;
            }
        } catch (Exception e) {
            return "Error extracting text: " + e.getMessage();
        }
    }

    private String rewriteBulletPoint(String bulletPoint, List<String> jobSkills) {
        try {
            // Create OpenAI API request
            String apiKey = System.getenv("OPENAI_API_KEY");
            if (apiKey == null) {
                return bulletPoint; // Return original if no API key
            }
            
            OkHttpClient client = new OkHttpClient();
            ObjectMapper mapper = new ObjectMapper();
            
            Map<String, Object> requestBody = new HashMap<>();
            requestBody.put("model", "gpt-3.5-turbo");
            
            List<Map<String, String>> messages = new ArrayList<>();
            Map<String, String> systemMessage = new HashMap<>();
            systemMessage.put("role", "system");
            systemMessage.put("content", "You are a professional resume expert. Rephrase the given bullet point to better match the job requirements while keeping it professional and concise. Focus on using relevant keywords and action verbs.");
            
            Map<String, String> userMessage = new HashMap<>();
            userMessage.put("role", "user");
            userMessage.put("content", "Job skills: " + String.join(", ", jobSkills) + "\n\nRephrase this bullet point: " + bulletPoint);
            
            messages.add(systemMessage);
            messages.add(userMessage);
            requestBody.put("messages", messages);
            requestBody.put("max_tokens", 150);
            requestBody.put("temperature", 0.7);
            
            String jsonBody = mapper.writeValueAsString(requestBody);
            
            okhttp3.RequestBody body = okhttp3.RequestBody.create(jsonBody, okhttp3.MediaType.get("application/json"));
            Request request = new Request.Builder()
                .url("https://api.openai.com/v1/chat/completions")
                .addHeader("Authorization", "Bearer " + apiKey)
                .addHeader("Content-Type", "application/json")
                .post(body)
                .build();
            
            try (Response response = client.newCall(request).execute()) {
                if (response.isSuccessful() && response.body() != null) {
                    String responseBody = response.body().string();
                    JsonNode jsonResponse = mapper.readTree(responseBody);
                    
                    if (jsonResponse.has("choices") && jsonResponse.get("choices").isArray() && 
                        jsonResponse.get("choices").size() > 0) {
                        String rewritten = jsonResponse.get("choices").get(0)
                            .get("message").get("content").asText();
                        return rewritten.trim();
                    }
                }
            }
            
            return bulletPoint; // Return original if API call fails
            
        } catch (Exception e) {
            return bulletPoint; // Return original on any error
        }
    }

    private List<String> extractSkills(String text) {
        // Enhanced skill extraction with more technical terms
        List<String> allSkills = new ArrayList<>();
        
        // Programming languages
        String[] languages = {"Java", "Python", "JavaScript", "TypeScript", "C++", "C#", "Go", "Rust", "Swift", "Kotlin", "Scala", "PHP", "Ruby", "Perl", "R", "MATLAB", "SQL", "HTML", "CSS", "React", "Angular", "Vue", "Node.js", "Express", "Spring", "Django", "Flask", "FastAPI", "Laravel", "Ruby on Rails"};
        
        // Frameworks and tools
        String[] frameworks = {"Spring Boot", "React", "Angular", "Vue.js", "Node.js", "Express", "Django", "Flask", "FastAPI", "Laravel", "Ruby on Rails", "ASP.NET", "JUnit", "Jest", "Mocha", "Selenium", "Docker", "Kubernetes", "AWS", "Azure", "GCP", "Git", "Jenkins", "Maven", "Gradle", "npm", "yarn", "Webpack", "Babel", "TypeScript", "MongoDB", "PostgreSQL", "MySQL", "Redis", "Elasticsearch", "Kafka", "RabbitMQ", "REST API", "GraphQL", "Microservices", "CI/CD", "DevOps", "Agile", "Scrum", "JIRA", "Confluence", "Slack", "Trello"};
        
        // Technical skills
        String[] technicalSkills = {"Machine Learning", "Deep Learning", "Data Science", "Data Analysis", "Big Data", "Hadoop", "Spark", "TensorFlow", "PyTorch", "Scikit-learn", "Pandas", "NumPy", "Matplotlib", "Seaborn", "Jupyter", "Tableau", "Power BI", "ETL", "Data Warehousing", "Business Intelligence", "Statistics", "Linear Algebra", "Calculus", "Probability", "Optimization", "Algorithm Design", "Data Structures", "System Design", "Architecture", "Security", "Authentication", "Authorization", "OAuth", "JWT", "SSL/TLS", "Encryption", "Penetration Testing", "Vulnerability Assessment", "Network Security", "Cloud Security", "Compliance", "GDPR", "HIPAA", "SOX", "PCI DSS"};
        
        // Soft skills
        String[] softSkills = {"Leadership", "Communication", "Teamwork", "Problem Solving", "Critical Thinking", "Creativity", "Adaptability", "Time Management", "Project Management", "Customer Service", "Sales", "Marketing", "Business Development", "Strategic Planning", "Risk Management", "Change Management", "Mentoring", "Training", "Presentation", "Public Speaking", "Negotiation", "Conflict Resolution", "Decision Making", "Analytical Thinking", "Attention to Detail", "Organization", "Planning", "Coordination", "Collaboration", "Innovation", "Entrepreneurship"};
        
        allSkills.addAll(Arrays.asList(languages));
        allSkills.addAll(Arrays.asList(frameworks));
        allSkills.addAll(Arrays.asList(technicalSkills));
        allSkills.addAll(Arrays.asList(softSkills));
        
        List<String> foundSkills = new ArrayList<>();
        String lowerText = text.toLowerCase();
        
        for (String skill : allSkills) {
            if (lowerText.contains(skill.toLowerCase())) {
                foundSkills.add(skill);
            }
        }
        
        return foundSkills;
    }
} 