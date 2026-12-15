package com.example.customerapi.customer;

import com.example.customerapi.security.Roles;
import io.quarkus.test.junit.QuarkusTest;
import io.quarkus.test.security.TestSecurity;
import io.restassured.http.ContentType;
import org.junit.jupiter.api.Test;

import static io.restassured.RestAssured.given;
import static org.hamcrest.Matchers.containsString;
import static org.hamcrest.Matchers.hasItem;
import static org.hamcrest.Matchers.hasSize;
import static org.hamcrest.Matchers.is;
import static org.hamcrest.Matchers.notNullValue;
import static org.hamcrest.Matchers.nullValue;

@QuarkusTest
class CustomerResourceTest {

    private static final String CUSTOMERS = "/api/v1/customers";

    // --- GET list

    @Test
    @TestSecurity(user = "reader", roles = Roles.CRM_READ)
    void listReturnsCustomers() {
        given().when().get(CUSTOMERS)
                .then().statusCode(200)
                .body("customerId", hasItem(1));
    }

    @Test
    @TestSecurity(user = "reader", roles = Roles.CRM_READ)
    void listRejectsInvalidPaging() {
        given().queryParam("pageSize", 0).when().get(CUSTOMERS)
                .then().statusCode(400)
                .body("errorId", nullValue())
                .body("errorMessages.path", hasItem(containsString("pageSize")));
    }

    // --- GET by id

    @Test
    @TestSecurity(user = "reader", roles = Roles.CRM_READ)
    void getReturnsCustomer() {
        given().when().get(CUSTOMERS + "/1")
                .then().statusCode(200)
                .body("customerId", is(1))
                .body("name", is("Acme Corp"));
    }

    @Test
    @TestSecurity(user = "reader", roles = Roles.CRM_READ)
    void getReturns404WhenMissing() {
        given().when().get(CUSTOMERS + "/999").then().statusCode(404);
    }

    // --- POST

    @Test
    @TestSecurity(user = "writer", roles = Roles.CRM_WRITE)
    void createReturns201WithLocation() {
        given().contentType(ContentType.JSON)
                .body(new NewCustomerRequest("Initech", "hello@initech.example.com"))
                .when().post(CUSTOMERS)
                .then().statusCode(201)
                .header("Location", containsString(CUSTOMERS + "/"))
                .body("customerId", notNullValue())
                .body("name", is("Initech"));
    }

    @Test
    @TestSecurity(user = "writer", roles = Roles.CRM_WRITE)
    void createReturns400WithEveryViolation() {
        given().contentType(ContentType.JSON)
                .body(new NewCustomerRequest("", "not-an-email"))
                .when().post(CUSTOMERS)
                .then().statusCode(400)
                .body("errorId", nullValue())
                .body("errorMessages", hasSize(2))
                .body("errorMessages.path", hasItem("create.request.name"))
                .body("errorMessages.message", hasItem("Email must be a valid email address"));
    }

    // --- PUT

    @Test
    @TestSecurity(user = "writer", roles = Roles.CRM_WRITE)
    void updateReturnsCustomer() {
        given().contentType(ContentType.JSON)
                .body(new EditCustomerRequest("Globex Corporation", "contact@globex.example.com"))
                .when().put(CUSTOMERS + "/2")
                .then().statusCode(200)
                .body("customerId", is(2))
                .body("name", is("Globex Corporation"));
    }

    @Test
    @TestSecurity(user = "writer", roles = Roles.CRM_WRITE)
    void updateReturns400WhenInvalid() {
        given().contentType(ContentType.JSON)
                .body(new EditCustomerRequest("Globex", ""))
                .when().put(CUSTOMERS + "/2")
                .then().statusCode(400)
                .body("errorMessages.path", hasItem("update.request.email"));
    }

    @Test
    @TestSecurity(user = "writer", roles = Roles.CRM_WRITE)
    void updateReturns404WhenMissing() {
        given().contentType(ContentType.JSON)
                .body(new EditCustomerRequest("Nobody", "nobody@example.com"))
                .when().put(CUSTOMERS + "/999")
                .then().statusCode(404);
    }

    // --- DELETE

    @Test
    @TestSecurity(user = "writer", roles = Roles.CRM_WRITE)
    void deleteReturns204() {
        given().when().delete(CUSTOMERS + "/3").then().statusCode(204);
    }

    @Test
    @TestSecurity(user = "writer", roles = Roles.CRM_WRITE)
    void deleteReturns404WhenMissing() {
        given().when().delete(CUSTOMERS + "/999").then().statusCode(404);
    }

    // --- Security

    @Test
    void unauthenticatedReturns401() {
        given().when().get(CUSTOMERS + "/1").then().statusCode(401);
    }

    @Test
    @TestSecurity(user = "reader", roles = Roles.CRM_READ)
    void missingRoleReturns403() {
        given().contentType(ContentType.JSON)
                .body(new NewCustomerRequest("Initech", "hello@initech.example.com"))
                .when().post(CUSTOMERS)
                .then().statusCode(403);
    }

    // --- Framework errors must keep their status (not become 500)

    @Test
    @TestSecurity(user = "writer", roles = Roles.CRM_WRITE)
    void malformedJsonReturns400() {
        given().contentType(ContentType.JSON).body("{\"name\": ")
                .when().post(CUSTOMERS)
                .then().statusCode(400)
                .body("errorId", nullValue())
                .body("errorMessages.message", hasItem("Bad Request"));
    }

    @Test
    @TestSecurity(user = "writer", roles = Roles.CRM_WRITE)
    void unsupportedMethodReturns405() {
        given().when().patch(CUSTOMERS + "/1")
                .then().statusCode(405)
                .body("errorMessages.message", hasItem("Method Not Allowed"));
    }

    @Test
    @TestSecurity(user = "writer", roles = Roles.CRM_WRITE)
    void unsupportedMediaTypeReturns415() {
        given().contentType(ContentType.TEXT).body("hello")
                .when().post(CUSTOMERS)
                .then().statusCode(415)
                .body("errorMessages.message", hasItem("Unsupported Media Type"));
    }

    @Test
    @TestSecurity(user = "reader", roles = Roles.CRM_READ)
    void unknownPathReturns404() {
        given().when().get("/api/v1/nothing-here")
                .then().statusCode(404)
                .body("errorMessages.message", hasItem("Not Found"));
    }
}
