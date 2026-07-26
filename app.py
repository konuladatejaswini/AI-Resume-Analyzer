from flask import Flask,render_template,request,send_file
from pypdf import PdfReader
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from reportlab.platypus import SimpleDocTemplate,Paragraph
from reportlab.lib.styles import getSampleStyleSheet
app = Flask(__name__)
def create_pdf(matched_skills,missing_skills,skill_match_percentage,ai_match_percentage,recommendations):
    doc=SimpleDocTemplate("resume_analysis.pdf")
    styles=getSampleStyleSheet()
    story=[]
    story.append(Paragraph("AI Resume Analysis Report",styles["Heading1"]))
    story.append(Paragraph(f"Skill Match Percentage:{skill_match_percentage}%",styles["BodyText"]))
    story.append(Paragraph(f"AI Match Percentage:{ai_match_percentage}%",styles["BodyText"]))
    story.append(Paragraph("<b>Matched skills</b>",styles["Heading1"]))
    for skill in matched_skills:
        story.append(Paragraph(skill,styles["BodyText"]))
    story.append(Paragraph("<b>Missig Skills:</b>",styles["Heading1"]))
    for skill in missing_skills:
        story.append(Paragraph(skill,styles["BodyText"]))
    story.append(Paragraph("<b>Recommendations</b>",styles["Heading1"]))
    for item in recommendations:
        story.append(Paragraph(item,styles["BodyText"]))
        doc.build(story)
@app.route("/download")
def download():
    return send_file("resume_analysis.pdf",as_attachment=True)
@app.route("/",methods=["GET","POST"])
def home():
    if request.method == "POST":
        job_description = request.form["job_description"]
        job_description = job_description.lower()
        resume = request.files["resume"]
        reader = PdfReader(resume)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        print(text)
        print(job_description)
        print(resume.filename)
        all_skills = [
            "python",
            "java",
            "c++",
            "html",
            "css",
            "javascript",
            "react",
            "flask",
            "django",
            "sql",
            "mysql",
            "machine learning",
            "deep learning",
            "tensorflow",
            "pandas",
            "numpy",
            "git",
            "docker",
            "aws"

        ]
        required_skills = []
        for skill in all_skills:
            if skill in job_description:
                required_skills.append(skill)
                 
        resume_text = text.lower()
        resume_text = re.sub(r'(?<=\w)\s(?=\w)','',resume_text)
        matched_skills =[]
        for skill in required_skills:
            if skill in resume_text:
                matched_skills.append(skill)
        print("Matched Skills:",matched_skills) 
        skill_match_percentage = (len(matched_skills) / len(required_skills)) * 100
        print("Skill Match Percentage:",round(skill_match_percentage,2),"%")
        missing_skills = []
        for skill in required_skills:
            if skill not in resume_text:
                missing_skills.append(skill)
        print("Missing Skills:",missing_skills)
        documents  =[resume_text,job_description.lower()]
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform(documents)
        similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
        ai_match_percentage = similarity[0][0]*100
        print("AI Match Percentage:", round(ai_match_percentage,2),"%")
        print("Required Skills:",required_skills)
        print("Matched Skills:",matched_skills)
        print("Missing Skills:",missing_skills) 
        print("Skill Match Percentage:",round(skill_match_percentage,2),"%")
        print("AI Match Percentage:", round(ai_match_percentage,2),"%")
        recommendations = {
            "python": "Practice Python programming.",
            "html": "Learn semantic HTML.",
            "css": "Improve responsive CSS skills.",
            "javascript": "Build interactive web pages.",
            "flask": "Learn Flask for backend development.",
            "sql": "Practice SQL queries.",
            "react": "Build React projects.",
            "machine learning": "Study ML algorithms and Scikit-learn.",
            "git": "Learn Git and GitHub.",
            "docker": "Understand containerization.",
            "aws": "Learn cloud deployment."
        }

        skill_recommendations=[]
        for skill in missing_skills:
            if skill in recommendations:
                skill_recommendations.append(recommendations[skill])
        create_pdf(
            matched_skills,
            missing_skills,
            round(skill_match_percentage,2),
            round(ai_match_percentage,2),
            skill_recommendations
        )
        if skill_match_percentage>=80:
            status="Excellent Match"
        elif skill_match_percentage>=50:
            status="Good Match"
        else:
            status="Needs Improvement"
        return render_template(
            "index.html",
            matched_skills=matched_skills,
            missing_skills=missing_skills,
        skill_match_percentage=round(skill_match_percentage,2),
            ai_match_percentage=round(ai_match_percentage,2),
            skill_recommendations=skill_recommendations,
            status=status
        )
    
        return render_template("index.html",matched_skills=matched_skills,missing_skills=missing_skills,skill_match_percentage=round(skill_match_percentage,2),ai_match_percentage=round(ai_match_percentage,2))
    return render_template("index.html")
if __name__ == "__main__":
    app.run(debug=True)