from falcon_datahub.response import ApiResponse


def test_data_aninhado_e_mensagem():
    body = {"success": True, "message": "ok", "data": {"marca": "VOLKSWAGEN"}}
    r = ApiResponse.from_body(body, 200)
    assert r.success is True
    assert r.get("marca") == "VOLKSWAGEN"
    assert r["marca"] == "VOLKSWAGEN"


def test_paginacao_bloco_irmao():
    body = {
        "data": [{"id": 1}, {"id": 2}],
        "pagination": {"current_page": 1, "per_page": 15, "total": 5000},
    }
    r = ApiResponse.from_body(body, 200)
    assert isinstance(r.data, list)
    assert r.meta["total"] == 5000
    assert r.meta["current_page"] == 1


def test_paginacao_laravel_dentro_de_data():
    body = {"data": {"current_page": 2, "total": 30, "data": [{"id": 9}]}}
    r = ApiResponse.from_body(body, 200)
    assert r.data == [{"id": 9}]
    assert r.meta["current_page"] == 2


def test_corpo_nao_dict():
    r = ApiResponse.from_body([1, 2, 3], 200)
    assert r.data == [1, 2, 3]
    assert r.success is True
