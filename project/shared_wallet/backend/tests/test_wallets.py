from tests.conftest import add_expense, join


def test_new_wallet_has_owner_and_default_categories(api):
    """ the creator is the owner; eight categories are ready """
    api.register("ravi")
    wallet = api.post("ravi", "/wallets", json={"name": "Goa trip", "description": "March"})
    assert wallet.status_code == 201
    assert wallet.json()["my_role"] == "owner"
    names = [c["name"] for c in api.get("ravi", "/wallets/1/categories").json()]
    assert names == ["Rent", "Groceries", "Electricity", "Internet", "Eating out", "Travel", "Shopping", "Other"]


def test_my_wallets_cards_show_role_balance_and_count(api, flat):
    """ each card: role, my balance there, how many people """
    add_expense(api, flat, "ravi", 30000, "ravi", ["ravi", "priya", "arjun"])
    card = api.get("priya", "/wallets").json()[0]
    assert (card["name"], card["my_role"], card["my_balance_paise"], card["member_count"]) == ("Flat 302", "member", -10000, 3)


def test_strangers_get_404_not_403(api, flat):
    """ someone outside the wallet can't even learn it exists """
    api.register("stranger")
    for url in (flat.url, f"{flat.url}/expenses", f"{flat.url}/balances", f"{flat.url}/activity"):
        response = api.get("stranger", url)
        assert response.status_code == 404
        assert response.json() == {"error": "not_found", "detail": "Wallet not found"}


def test_invite_rules(api, flat):
    """ username must exist, not be in the wallet, and have no pending invite; only the owner invites """
    api.register("meera")
    assert api.post("ravi", f"{flat.url}/invites", json={"username": "ghost", "role": "member"}).status_code == 404
    assert api.post("ravi", f"{flat.url}/invites", json={"username": "priya", "role": "member"}).json()["detail"] == "Priya is already in this wallet"
    assert api.post("priya", f"{flat.url}/invites", json={"username": "meera", "role": "member"}).status_code == 403
    first = api.post("ravi", f"{flat.url}/invites", json={"username": "meera", "role": "viewer"})
    assert first.status_code == 201
    assert api.post("ravi", f"{flat.url}/invites", json={"username": "meera", "role": "viewer"}).json()["detail"] == "Meera already has a pending invite"
    assert [i["username"] for i in api.get("arjun", f"{flat.url}/invites").json()] == ["meera"]
    mine = api.get("meera", "/invites").json()
    assert (mine[0]["wallet_name"], mine[0]["invited_by_name"], mine[0]["role"]) == ("Flat 302", "Ravi", "viewer")


def test_decline_and_cancel(api, flat):
    """ declining closes the invite; the owner can cancel one """
    api.register("meera")
    api.register("kabir")
    meera = api.post("ravi", f"{flat.url}/invites", json={"username": "meera", "role": "member"}).json()["id"]
    kabir = api.post("ravi", f"{flat.url}/invites", json={"username": "kabir", "role": "member"}).json()["id"]
    assert api.post("meera", f"/invites/{meera}/decline").status_code == 204
    assert api.delete("ravi", f"{flat.url}/invites/{kabir}").status_code == 204
    assert api.post("kabir", f"/invites/{kabir}/accept").status_code == 404
    assert api.get("meera", flat.url).status_code == 404
    assert api.get("ravi", f"{flat.url}/invites").json() == []


def test_member_becomes_viewer_only_at_zero_balance(api, flat):
    """ viewers can't owe, so a member with a balance can't become one """
    add_expense(api, flat, "ravi", 30000, "ravi", ["ravi", "priya", "arjun"])
    refused = api.patch("ravi", f"{flat.url}/members/{flat.ids['priya']}", json={"role": "viewer"})
    assert refused.status_code == 409
    assert refused.json()["detail"] == "Settle up first: Priya's balance is -₹100.00"
    api.post("priya", f"{flat.url}/settlements", json={"from_user_id": flat.ids["priya"], "to_user_id": flat.ids["ravi"],
                                                      "amount_paise": 10000, "settled_on": "2027-01-15"})
    changed = api.patch("ravi", f"{flat.url}/members/{flat.ids['priya']}", json={"role": "viewer"})
    assert changed.json()["role"] == "viewer"
    assert add_expense(api, flat, "priya", 500, "priya", ["priya"]).status_code == 403


def test_viewer_gets_403_and_cant_be_in_a_split(api, flat):
    """ the backend checks roles even if the screen hides the button """
    api.register("meera")
    join(api, flat.id, "meera", "viewer")
    flat.ids["meera"] = api.ids["meera"]
    blocked = add_expense(api, flat, "meera", 500, "ravi", ["ravi"])
    assert blocked.status_code == 403
    assert blocked.json() == {"error": "permission_denied", "detail": "Viewers can't add expenses"}
    in_split = add_expense(api, flat, "ravi", 500, "ravi", ["ravi", "meera"])
    assert in_split.status_code == 422
    assert in_split.json()["detail"] == "Meera can't be in a split: only owners and members can"
    assert api.get("meera", f"{flat.url}/balances").status_code == 200


def test_remove_and_leave_need_zero_balance(api, flat):
    """ "settle up first"; the owner can neither be removed nor leave """
    add_expense(api, flat, "ravi", 20000, "ravi", ["ravi", "arjun"])
    assert api.delete("ravi", f"{flat.url}/members/{flat.ids['arjun']}").status_code == 409
    assert api.post("arjun", f"{flat.url}/leave").status_code == 409
    assert api.post("ravi", f"{flat.url}/leave").json()["detail"] == "Hand over ownership before leaving"
    assert api.delete("ravi", f"{flat.url}/members/{flat.ids['ravi']}").status_code == 422
    assert api.delete("priya", f"{flat.url}/members/{flat.ids['arjun']}").status_code == 403
    assert api.delete("ravi", f"{flat.url}/members/{flat.ids['priya']}").status_code == 204
    assert api.get("priya", flat.url).status_code == 404


def test_hand_over_ownership(api, flat):
    """ only to a member; the old owner becomes a member and can then leave """
    api.register("meera")
    join(api, flat.id, "meera", "viewer")
    assert api.post("ravi", f"{flat.url}/transfer-ownership", json={"user_id": api.ids["meera"]}).status_code == 422
    assert api.post("ravi", f"{flat.url}/transfer-ownership", json={"user_id": flat.ids["priya"]}).status_code == 204
    roles = {m["username"]: m["role"] for m in api.get("ravi", f"{flat.url}/members").json()}
    assert roles == {"priya": "owner", "ravi": "member", "arjun": "member", "meera": "viewer"}
    assert api.post("ravi", f"{flat.url}/leave").status_code == 204


def test_archived_wallet_is_read_only(api, flat):
    """ every change is refused until the owner reopens it """
    assert api.put("priya", f"{flat.url}/archive", json={"archived": True}).status_code == 403
    assert api.put("ravi", f"{flat.url}/archive", json={"archived": True}).json()["archived"] is True
    refused = add_expense(api, flat, "ravi", 500, "ravi", ["ravi"])
    assert refused.status_code == 409
    assert refused.json()["detail"] == "This wallet is archived"
    assert api.get("priya", f"{flat.url}/dashboard").status_code == 200
    api.put("ravi", f"{flat.url}/archive", json={"archived": False})
    assert add_expense(api, flat, "ravi", 500, "ravi", ["ravi"]).status_code == 201


def test_categories(api, flat):
    """ owner adds (unique, ignoring case), renames and hides; a hidden one can't be picked for new expenses """
    assert api.post("priya", f"{flat.url}/categories", json={"name": "Gas"}).status_code == 403
    gas = api.post("ravi", f"{flat.url}/categories", json={"name": "Gas"})
    assert gas.status_code == 201
    assert api.post("ravi", f"{flat.url}/categories", json={"name": "gas"}).status_code == 409
    old = add_expense(api, flat, "ravi", 1000, "ravi", ["ravi"], category="Travel").json()
    hidden = api.patch("ravi", f"{flat.url}/categories/{flat.cat['Travel']}", json={"hidden": True})
    assert hidden.json() == {"id": flat.cat["Travel"], "name": "Travel", "hidden": True}
    assert add_expense(api, flat, "ravi", 1000, "ravi", ["ravi"], category="Travel").json()["detail"] == "The Travel category is hidden"
    assert api.get("ravi", f"{flat.url}/expenses/{old['id']}").json()["category_name"] == "Travel"
