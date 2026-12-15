package com.example.customerapi.ui;

import io.quarkiverse.quinoa.testing.QuinoaTestProfiles;
import io.quarkus.test.junit.QuarkusTest;
import io.quarkus.test.junit.TestProfile;
import org.junit.jupiter.api.Test;

import static io.restassured.RestAssured.given;
import static org.hamcrest.Matchers.containsString;

@QuarkusTest
@TestProfile(QuinoaTestProfiles.Enable.class)
class SpaRoutingTest {

    @Test
    void angularRouteServesIndexHtml() {
        given().when().get("/customers")
                .then().statusCode(200)
                .contentType(containsString("text/html"))
                .body(containsString("<app-root"));
    }

    @Test
    void unknownApiPathReturnsJson404() {
        given().when().get("/api/v1/nothing-here")
                .then().statusCode(404)
                .contentType(containsString("application/json"));
    }
}
