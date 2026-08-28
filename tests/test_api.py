import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.mark.asyncio
async def test_health_and_root():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        res = await ac.get("/health")
        assert res.status_code == 200
        assert res.json()["status"] == "ok"
        
        root_res = await ac.get("/")
        assert root_res.status_code == 200

@pytest.mark.asyncio
async def test_app_data_and_translations():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        res = await ac.post("/api/getAppData", json={"countryName": "United States"})
        assert res.status_code == 200
        data = res.json()
        assert data["responseCode"] == 200
        assert "statusData" in data["results"]
        assert len(data["results"]["statusData"]["activities"]) > 0
        
        tr_res = await ac.post("/translation/getScreenTranslation", json={"roleType": "SCHOOL"})
        assert tr_res.status_code == 200
        tr_data = tr_res.json()
        assert "registerScreen" in tr_data["results"]

@pytest.mark.asyncio
async def test_auth_signup_signin_flow():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # Signup with boolean address from geolocation fallback
        signup_payload = {
            "firstName": "Arslan",
            "lastName": "bin Jaffar",
            "emailAddress": "arslan.test@martialarts.com",
            "phoneNumber": "+923419789822",
            "password": "Pa$$w0rd!",
            "countryName": "United States",
            "countryCode": "+1",
            "roleId": 1,
            "channel": "Web",
            "address": False,
            "city": "Not Available",
            "state": "Not Available"
        }
        signup_res = await ac.post("/api/auth/signup", json=signup_payload)
        assert signup_res.status_code == 200
        assert signup_res.json()["responseCode"] == 200
        
        # Signin
        signin_res = await ac.post("/api/auth/signin", json={
            "emailAddress": "arslan.test@martialarts.com",
            "password": "Pa$$w0rd!"
        })
        assert signin_res.status_code == 200
        signin_data = signin_res.json()
        assert "jwtDetails" in signin_data["results"]
        token = signin_data["results"]["jwtDetails"]["token"]
        assert token is not None

@pytest.mark.asyncio
async def test_otp_flow():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        gen_res = await ac.post("/otp/generate", json={
            "emailAddress": "test_otp@martialarts.com",
            "useCase": "REGISTRATION"
        })
        assert gen_res.status_code == 200
        otp_code = gen_res.json()["results"]["otpCode"]
        
        verify_res = await ac.post("/otp/verifyOTP", json={
            "emailAddress": "test_otp@martialarts.com",
            "otpCode": otp_code,
            "useCase": "REGISTRATION"
        })
        assert verify_res.status_code == 200
        assert verify_res.json()["results"]["verified"] is True

@pytest.mark.asyncio
async def test_school_and_branch_flow():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # Create School
        school_res = await ac.post("/school/create", json={
            "businessName": "Dragon Martial Arts Dojo",
            "businessType": "1",
            "address": "456 Kung Fu Ave, San Francisco, CA",
            "phoneNumber": "+14155551234",
            "belts": True,
            "selectedActivities": ["1", "3", "4"],
            "selectedFacilities": ["1", "2", "3"],
            "description": "Premier martial arts academy"
        })
        assert school_res.status_code == 200
        school_data = school_res.json()["results"]
        school_id = school_data["id"]
        
        # Create Branch
        branch_res = await ac.post("/branch/create", json={
            "schoolId": school_id,
            "branchName": "Downtown Branch",
            "branchType": "Dojo",
            "address": "789 Market St, San Francisco, CA",
            "phoneNumber": "+14155555678",
            "belts": True,
            "description": "Downtown Dojo Branch"
        })
        assert branch_res.status_code == 200
        
        # Get Branches
        get_b_res = await ac.get(f"/branch/getBySchoolId?schoolId={school_id}")
        assert get_b_res.status_code == 200
        assert len(get_b_res.json()["results"]) >= 1

@pytest.mark.asyncio
async def test_social_newsfeed_flow():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # Create Post
        post_res = await ac.post("/post/create", json={
            "userId": 1,
            "description": "Graduation ceremony for new Black Belts today! 🥋",
            "imagesURLS": ["https://images.unsplash.com/photo-1555597673-b21d5c935865"]
        })
        assert post_res.status_code == 200
        post_id = post_res.json()["results"]["postId"]
        
        # Like Post
        like_res = await ac.post("/newsfeed/like", json={"newsFeedId": post_id, "userId": 1})
        assert like_res.status_code == 200
        assert like_res.json()["results"]["isLiked"] is True
        
        # Add Comment
        comm_res = await ac.post("/newsfeed/addcomment", json={
            "newsFeedId": post_id,
            "userId": 1,
            "comment": "Congratulations to all the martial artists!"
        })
        assert comm_res.status_code == 200
        
        # Get Newsfeed
        feed_res = await ac.get("/newsfeed/getall?pageNo=1")
        assert feed_res.status_code == 200
        assert len(feed_res.json()["results"]["newsFeedList"]) >= 1

@pytest.mark.asyncio
async def test_franchise_and_user_profile_flow():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # Create Franchise
        fr_res = await ac.post("/franchise/create", json={
            "schoolId": 1,
            "franchiseName": "West Coast Franchise",
            "franchiseType": "Multi-Unit",
            "address": "123 Ocean Blvd, Santa Monica, CA",
            "phoneNumber": "+13105551212",
            "royaltyPercentage": "8%"
        })
        assert fr_res.status_code == 200
        assert fr_res.json()["results"]["franchiseName"] == "West Coast Franchise"
        
        # Get User Profile
        prof_res = await ac.get("/user/viewUserProfile?userId=1")
        assert prof_res.status_code == 200
        assert "postList" in prof_res.json()["results"]

@pytest.mark.asyncio
async def test_billing_and_credit_cards():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # Add Credit Card
        card_res = await ac.post("/creditCard/addCreditCard", json={
            "userId": 1,
            "cardNumber": "4242424242424242",
            "cardHolderName": "Master Sensei",
            "expMonth": "12",
            "expYear": "2028",
            "isDefault": True
        })
        assert card_res.status_code == 200
        assert card_res.json()["results"]["cardNumberLast4"] == "4242"
        
        # Load Cards
        load_res = await ac.get("/creditCard/loadAllCreditCards?userId=1")
        assert load_res.status_code == 200
        assert len(load_res.json()["results"]) >= 1
        
        # Charge Plan
        charge_res = await ac.post("/creditCard/chargeCustomerByPlan", json={
            "userId": 1,
            "planId": 1,
            "amount": 49.00,
            "currency": "USD"
        })
        assert charge_res.status_code == 200
        assert charge_res.json()["results"]["status"] == "Success"
