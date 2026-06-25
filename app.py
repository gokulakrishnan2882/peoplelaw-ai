"""
PeopleLaw AI — Main Flask Application
"""
import os
import logging
from datetime import timedelta

from flask import Flask
from dotenv import load_dotenv

from extensions import db, bcrypt, jwt, cors
from routes import main_bp, auth_bp, legal_bp, feed_bp, admin_bp

load_dotenv()
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')


def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')

    # ── Configuration ─────────────────────────────────────────
    app.config['SECRET_KEY']           = os.getenv('SECRET_KEY', 'peoplelaw-super-secret-key-2024')
    app.config['JWT_SECRET_KEY']       = os.getenv('JWT_SECRET_KEY', 'peoplelaw-jwt-secret-2024')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(days=7)

    # MySQL / SQLite fallback
    db_host = os.getenv('DB_HOST', 'localhost')
    db_port = os.getenv('DB_PORT', '3306')
    db_name = os.getenv('DB_NAME', 'peoplelaw')
    db_user = os.getenv('DB_USER', 'root')
    db_pass = os.getenv('DB_PASSWORD', '')

    if db_pass:
        db_uri = f'mysql+pymysql://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}?charset=utf8mb4'
    else:
        # Fallback to SQLite for easy local development without MySQL
        db_uri = 'sqlite:///peoplelaw.db'
        app.logger.warning("No DB_PASSWORD set — using SQLite at instance/peoplelaw.db")

    app.config['SQLALCHEMY_DATABASE_URI']        = db_uri
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ENGINE_OPTIONS']      = {'pool_pre_ping': True}

    # ── Init Extensions ────────────────────────────────────────
    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r'/api/*': {'origins': '*'}})

    # ── Register Blueprints ────────────────────────────────────
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(legal_bp)
    app.register_blueprint(feed_bp)
    app.register_blueprint(admin_bp)

    # ── Create Tables & Seed Data ─────────────────────────────
    with app.app_context():
        db.create_all()
        _seed_if_empty()

    return app


def _seed_if_empty():
    """Seed categories and sample laws if DB is fresh."""
    from models import Category, Law, User
    from extensions import bcrypt as _bcrypt

    if Category.query.count() == 0:
        cats = [
            ('Labour & Employment', '⚙️', 'Salary disputes, termination, PF, ESI, overtime',
             ['My employer hasn\'t paid salary for 2 months',
              'I was terminated without notice', 'My PF is not being deposited']),
            ('Property & Housing', '🏠', 'Eviction, RERA, land disputes, rent agreements',
             ['My landlord locked my house without notice',
              'Builder not delivering flat on time', 'Illegal eviction']),
            ('Women\'s Rights', '👩', 'Domestic violence, POSH, dowry, harassment',
             ['My husband is physically abusing me',
              'My boss is harassing me at workplace', 'In-laws demanding dowry']),
            ('Consumer Rights', '🛒', 'Defective products, online fraud, refunds',
             ['I was sold a defective product online',
              'E-commerce not refunding my money', 'Insurance claim rejected']),
            ('Police & Criminal', '👮', 'FIR registration, illegal arrest, bail',
             ['Police is not registering my FIR',
              'I was arrested without reason', 'Cheque bounce case filed']),
            ('RTI', '📋', 'Right to Information, government transparency',
             ['Government office not providing information',
              'How to file RTI application', 'RTI reply not received']),
            ('Banking & Finance', '🏦', 'Unauthorized transactions, loan harassment',
             ['Bank made unauthorized debit from my account',
              'Loan recovery agents harassing me', 'Credit card fraud']),
            ('Education', '🎓', 'RTE, fee refund, discrimination, admission',
             ['School refusing admission to my child',
              'College not refunding fee', 'Discrimination in exam']),
            ('Cyber Crime', '💻', 'Online fraud, identity theft, stalking',
             ['Someone hacked my social media account',
              'I lost money in online fraud', 'Receiving threatening messages']),
            ('Medical', '💊', 'Medical negligence, insurance, disability',
             ['Doctor operated on wrong organ',
              'Hospital overcharging', 'Insurance not covering treatment']),
        ]
        for name, icon, desc, examples in cats:
            db.session.add(Category(name=name, icon=icon, description=desc, example_problems=examples))

    if Law.query.count() == 0:
        laws = [
            ('Payment of Wages Act', 1936, 'Labour & Employment', 'Section 5',
             'Time of Payment of Wages',
             'Wages must be paid before 7th or 10th of next month.',
             'Your employer must pay salary on time. Delay is illegal.',
             'salary wages payment delay employer',
             'Labour Commissioner Office', '14567', 'Within 1 year'),
            ('Consumer Protection Act', 2019, 'Consumer Rights', 'Section 35',
             'Complaints before District Commission',
             'File complaint against seller for defective goods or services.',
             'Sue any seller for defective product or bad service at the District Consumer Forum.',
             'consumer defective refund complaint product',
             'District Consumer Forum', '1915', 'Within 2 years'),
            ('Bharatiya Nyaya Sanhita (BNS)', 2023, 'Police & Criminal', 'Section 173',
             'FIR Registration',
             'Police must register every cognizable offence complaint as FIR.',
             'Police MUST register your FIR. Refusing is illegal.',
             'FIR police complaint register cognizable',
             'Superintendent of Police / Magistrate', '100', 'Immediately'),
        ]
        for args in laws:
            db.session.add(Law(act_name=args[0], year=args[1], category=args[2],
                               section_number=args[3], section_title=args[4],
                               description=args[5], plain_english=args[6],
                               keywords=args[7], complaint_authority=args[8],
                               helpline=args[9], time_limit=args[10]))

    if User.query.filter_by(role='admin').count() == 0:
        hashed = _bcrypt.generate_password_hash('Admin@123').decode('utf-8')
        db.session.add(User(full_name='Admin User', email='admin@peoplelaw.ai',
                            password=hashed, role='admin'))

    db.session.commit()


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
