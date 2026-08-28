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

@pytest.mark.asyncio
async def test_classes_and_bookings_flow():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. List classes
        res = await ac.get("/classes/list")
        assert res.status_code == 200
        data = res.json()["data"]
        assert len(data) >= 1
        class_id = data[0]["id"]

        # 2. Book a class
        book_res = await ac.post("/classes/book", json={"class_id": class_id, "booking_date": "Tomorrow"})
        assert book_res.status_code == 200
        booking_data = book_res.json()["data"]
        booking_id = booking_data["bookingId"]
        assert booking_id.startswith("BK-")

        # 3. Get my bookings
        my_bk_res = await ac.get("/classes/my-bookings")
        assert my_bk_res.status_code == 200
        bookings = my_bk_res.json()["data"]
        assert len(bookings["upcoming"]) >= 1

        # 4. Cancel booking
        cancel_res = await ac.post("/classes/cancel-booking", json={"booking_id": booking_id})
        assert cancel_res.status_code == 200

@pytest.mark.asyncio
async def test_attendance_and_qr_checkin_flow():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Get dynamic QR token
        token_res = await ac.get("/attendance/qr-token")
        assert token_res.status_code == 200
        token_data = token_res.json()["data"]
        qr_token = token_data["token"]
        assert "MARTIAL_APP_USER" in qr_token

        # 2. Scan QR code (Kiosk mode)
        scan_res = await ac.post("/attendance/scan-qr", json={"qr_token": qr_token, "branch_id": 1})
        assert scan_res.status_code == 200
        scan_data = scan_res.json()["data"]
        assert scan_data["totalAttendance"] >= 1

        # 3. Get attendance history
        hist_res = await ac.get("/attendance/history")
        assert hist_res.status_code == 200
        assert len(hist_res.json()["data"]["history"]) >= 1

@pytest.mark.asyncio
async def test_belt_progression_and_sub_accounts_flow():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Get Belt Progress
        progress_res = await ac.get("/belts/my-progress")
        assert progress_res.status_code == 200
        progress_data = progress_res.json()["data"]
        assert "currentBelt" in progress_data

        # 2. Promote Student
        promote_res = await ac.post("/belts/promote-student", json={
            "user_id": 1,
            "discipline": "Brazilian Jiu-Jitsu",
            "new_belt": "Purple Belt",
            "stripes": 0,
            "certificate_no": "CERT-BJJ-2026-PURPLE",
            "notes": "Promoted after winning Gold at National Open"
        })
        assert promote_res.status_code == 200
        assert promote_res.json()["data"]["newBelt"] == "Purple Belt"

        # 3. Create Sub-Account
        sub_create_res = await ac.post("/user/sub-accounts/create", json={
            "firstName": "Junior",
            "lastName": "Sensei",
            "relationship": "Child",
            "discipline": "Karate",
            "beltRank": "Yellow Belt"
        })
        assert sub_create_res.status_code == 200

        # 4. List Sub-Accounts
        subs_res = await ac.get("/user/sub-accounts")
        assert subs_res.status_code == 200
        assert len(subs_res.json()["data"]) >= 1

@pytest.mark.asyncio
async def test_universal_search_and_password_change():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Global Search
        search_res = await ac.get("/search?q=Jiu-Jitsu")
        assert search_res.status_code == 200
        search_data = search_res.json()["data"]
        assert "classes" in search_data
        assert "schools" in search_data
        assert "users" in search_data

        # 2. Change Password
        cp_res = await ac.post("/auth/change-password", json={
            "userId": 1,
            "currentPassword": "Password123!",
            "newPassword": "NewPassword123!"
        })
        assert cp_res.status_code == 200

@pytest.mark.asyncio
async def test_super_admin_and_conferencing():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        # 1. Super Admin Metrics
        sa_res = await ac.get("/super-admin/metrics")
        assert sa_res.status_code == 200
        assert "totalSchools" in sa_res.json()["data"]
        assert "grossMerchandiseValue" in sa_res.json()["data"]

        # 2. Super Admin Schools
        schools_res = await ac.get("/super-admin/schools/all")
        assert schools_res.status_code == 200
        assert len(schools_res.json()["data"]) >= 1

        # 3. Super Admin Verify School
        v_res = await ac.post("/super-admin/schools/verify", json={"school_id": 1, "status": "Verified Active"})
        assert v_res.status_code == 200

        # 4. Super Admin Global Transactions
        gt_res = await ac.get("/super-admin/transactions/global")
        assert gt_res.status_code == 200
        assert len(gt_res.json()["data"]) >= 1

        # 5. Create Live Meeting Room
        conf_create = await ac.post("/conferencing/rooms/create", json={
            "title": "BJJ Guard Retention Masterclass",
            "provider": "Zoom & WebRTC Hybrid",
            "host_name": "Master Rodrigo Silva"
        })
        assert conf_create.status_code == 200
        room_data = conf_create.json()["data"]
        room_id = room_data["roomId"]
        assert "liveStreamUrl" in room_data

        # 6. Get Room Details
        room_res = await ac.get(f"/conferencing/rooms/{room_id}")
        assert room_res.status_code == 200

        # 7. Post Chat Message
        chat_res = await ac.post("/conferencing/rooms/chat", json={
            "room_id": room_id,
            "sender_name": "Alex Fighter",
            "message": "Oss Sensei! Ready on Mat A.",
            "sender_role": "Student"
        })
        assert chat_res.status_code == 200


