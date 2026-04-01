"""
Database Models and Connection Management
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, JSON, BigInteger, Date, Text, Numeric
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy import Index
from datetime import datetime
import os

Base = declarative_base()


class MarketPrice(Base):
    """Market price data for all asset classes"""
    __tablename__ = 'market_prices'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    symbol = Column(String(20), nullable=False, index=True)
    asset_class = Column(String(20), nullable=False, index=True)  # fx, commodity, crypto, bond
    timestamp = Column(DateTime, nullable=False, index=True)
    open = Column(Numeric(18, 8))
    high = Column(Numeric(18, 8))
    low = Column(Numeric(18, 8))
    close = Column(Numeric(18, 8))
    volume = Column(BigInteger)
    source = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_prices_symbol_ts', 'symbol', 'timestamp', postgresql_using='btree'),
    )


class EconomicIndicator(Base):
    """Economic indicators data"""
    __tablename__ = 'economic_indicators'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    indicator_code = Column(String(20), nullable=False, index=True)
    indicator_name = Column(String(100), nullable=False)
    country = Column(String(3), nullable=False)
    release_date = Column(Date, nullable=False, index=True)
    actual_value = Column(Numeric(18, 4))
    forecast_value = Column(Numeric(18, 4))
    previous_value = Column(Numeric(18, 4))
    unit = Column(String(20))
    surprise_pct = Column(Numeric(8, 4))
    source = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_indicators_code_date', 'indicator_code', 'release_date', postgresql_using='btree'),
    )


class CapitalFlow(Base):
    """Capital flow data"""
    __tablename__ = 'capital_flows'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    flow_date = Column(Date, nullable=False, index=True)
    asset_class = Column(String(20), nullable=False, index=True)
    region = Column(String(20))
    flow_amount_usd = Column(Numeric(18, 2))
    flow_type = Column(String(10))  # inflow, outflow
    etf_ticker = Column(String(20))
    source = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index('idx_flows_date_class', 'flow_date', 'asset_class', postgresql_using='btree'),
    )


class DailyAnalysis(Base):
    """Daily analysis results"""
    __tablename__ = 'daily_analysis'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    analysis_date = Column(Date, nullable=False, unique=True, index=True)
    market_regime = Column(String(20))  # risk_on, risk_off, neutral
    dollar_trend = Column(String(20))  # strengthening, weakening, neutral
    liquidity_score = Column(Numeric(5, 2))
    risk_sentiment = Column(Numeric(5, 2))
    key_drivers = Column(JSON)
    recommendations = Column(JSON)
    confidence_level = Column(Numeric(5, 2))
    created_at = Column(DateTime, default=datetime.utcnow)


class AllocationRecommendation(Base):
    """Asset allocation recommendations"""
    __tablename__ = 'allocation_recommendations'
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    recommendation_date = Column(Date, nullable=False, index=True)
    asset_class = Column(String(20), nullable=False)
    action = Column(String(10))  # overweight, neutral, underweight
    target_weight = Column(Numeric(5, 2))
    rationale = Column(Text)
    time_horizon = Column(String(20))
    risk_level = Column(String(10))
    created_at = Column(DateTime, default=datetime.utcnow)


class DatabaseManager:
    """Database connection and session management"""
    
    def __init__(self, database_url: str):
        self.engine = create_engine(
            database_url,
            pool_size=20,
            max_overflow=40,
            pool_pre_ping=True,
            echo=False
        )
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine
        )
    
    def create_tables(self):
        """Create all tables"""
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self) -> Session:
        """Get database session"""
        return self.SessionLocal()
    
    def close_session(self, session: Session):
        """Close database session"""
        session.close()


# Initialize database manager
db_manager = None


def init_database(database_url: str):
    """Initialize database connection"""
    global db_manager
    db_manager = DatabaseManager(database_url)
    db_manager.create_tables()
    return db_manager


def get_db_session() -> Session:
    """Get database session"""
    if db_manager is None:
        raise RuntimeError("Database not initialized. Call init_database() first.")
    return db_manager.get_session()
