# API Endpoints and Schemas

OpenAPI UI: `/docs`

## Auth
- `POST /auth/register` `{email,password,display_name}` -> `UserOut`
- `POST /auth/login` `{email,password}` -> `{access_token,token_type}`
- `GET /auth/me` -> `UserOut`

## Leagues
- `GET /leagues`
- `POST /leagues` `{name,description}`
- `GET /leagues/{league_id}`
- `PATCH /leagues/{league_id}` `{name?,description?}`
- `POST /leagues/{league_id}/join`
- `POST /leagues/{league_id}/leave`
- `GET /leagues/{league_id}/members`
- `POST /leagues/{league_id}/members/{user_id}/role?role=owner|admin|mod|participant`

## Tournaments
- `GET /leagues/{league_id}/tournaments`
- `POST /leagues/{league_id}/tournaments` `{name,description,auto_approve,registration_type}`
- `GET /leagues/{league_id}/tournaments/{tournament_id}`
- `PATCH /leagues/{league_id}/tournaments/{tournament_id}`
- `POST /leagues/{league_id}/tournaments/{tournament_id}/register` `{team_name?}`
- `POST /leagues/{league_id}/tournaments/{tournament_id}/registrations/{registration_id}/approve`
- `POST /leagues/{league_id}/tournaments/{tournament_id}/bracket/generate`
- `GET /leagues/{league_id}/tournaments/{tournament_id}/matches`
- `POST /leagues/{league_id}/tournaments/{tournament_id}/matches/{match_id}/submit` `{score_a,score_b}`
- `POST /leagues/{league_id}/tournaments/{tournament_id}/matches/{match_id}/confirm`

## Minimal UI pages
- `/` league list
- `/leagues/{league_id}` league detail + tournament list
- `/create-league` create league helper page
- `/leagues/{league_id}/tournaments/{tournament_id}` tournament detail + bracket view
