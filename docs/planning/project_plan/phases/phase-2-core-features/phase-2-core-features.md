# Phase 2: Core Features

**Goal:** Essential LMS functionality for students, instructors, and administrators  
**Duration:** 17-23 weeks  
**Effort:** 68-138 hours (4-6 hours/week)  
**Target:** Q3-Q4 2026

## Overview

Phase 2 builds the core LMS features: portals, programs, courses, and user management. This phase delivers the minimum viable product (MVP) that provides value to users.

## Prerequisites

- Phase 1 completed
- Authentication system working
- Security foundation in place
- Staging environment operational

## Success Criteria

- [ ] Admins can create and manage programs
- [ ] Admins can create and manage courses
- [ ] Instructors can manage their assigned courses
- [ ] Students can view and enroll in courses
- [ ] All portals enforce proper access control
- [ ] FERPA compliance verified
- [ ] WCAG 2.2 AA compliance verified
- [ ] REST and GraphQL APIs documented
- [ ] 80%+ test coverage maintained

## Milestones

### Milestone 2.1: Portal Infrastructure (3-4 weeks)

**Goal:** Role-specific entry points with proper access control

#### Tasks

**2.1.1 Portal Routing (3-4 hours)**
- [ ] Create portal routes:
  - `/student` - Student portal
  - `/staff` - Staff portal (instructors + admins)
- [ ] Implement route guards
- [ ] Add entry_point to JWT token
- [ ] Test: Routes accessible by correct roles only

**2.1.2 Student Portal (4-5 hours)**
- [ ] Create student portal layout
- [ ] Implement navigation
- [ ] Add dashboard placeholder
- [ ] Enforce student role requirement
- [ ] Test: Only students can access

**2.1.3 Staff Portal (4-5 hours)**
- [ ] Create staff portal layout
- [ ] Implement navigation
- [ ] Add dashboard placeholder
- [ ] Enforce staff/admin role requirement
- [ ] Test: Only staff/admins can access

**2.1.4 Portal Access Control (3-4 hours)**
- [ ] Validate entry_point in JWT
- [ ] Prevent cross-portal access
- [ ] Log portal access attempts
- [ ] Add access control tests
- [ ] Test: Cross-portal access blocked

**2.1.5 Accessible UI Components (5-6 hours)**
- [ ] Create accessible component library:
  - Buttons
  - Forms
  - Tables
  - Modals
  - Navigation
- [ ] Ensure WCAG 2.2 AA compliance:
  - Semantic HTML
  - ARIA attributes
  - Keyboard navigation
  - Color contrast
  - Focus indicators
- [ ] Add accessibility tests
- [ ] Test: Screen reader compatible

**Milestone 2.1 Deliverables:**
- Student portal accessible
- Staff portal accessible
- Portal-based access control working
- Accessible UI component library
- WCAG 2.2 AA compliance verified

---

### Milestone 2.2: Program Management (4-6 weeks)

**Goal:** Admins can create and manage academic programs

#### Tasks

**2.2.1 Program Model (3-4 hours)**
- [ ] Create Program model:
  - UUID
  - Name
  - Code (unique)
  - Description
  - Status (active/inactive)
  - Created/updated timestamps
  - Created by (user UUID)
- [ ] Create database migration
- [ ] Add model tests
- [ ] Test: Program can be created

**2.2.2 Term Model (2-3 hours)**
- [ ] Create Term model:
  - UUID
  - Name
  - Code (unique)
  - Start date
  - End date
  - Status (active/inactive)
- [ ] Create database migration
- [ ] Add model tests
- [ ] Test: Term can be created

**2.2.3 Program-Term Relationship (2-3 hours)**
- [ ] Create ProgramTerm model:
  - Program (foreign key)
  - Term (foreign key)
  - Unique constraint
- [ ] Create database migration
- [ ] Add relationship tests
- [ ] Test: Programs linked to terms

**2.2.4 Program API (REST) (4-5 hours)**
- [ ] Create REST API endpoints:
  - GET /api/v1/programs (list)
  - GET /api/v1/programs/{id} (detail)
  - POST /api/v1/programs (create)
  - PUT /api/v1/programs/{id} (update)
  - DELETE /api/v1/programs/{id} (delete)
- [ ] Implement serializers
- [ ] Add permission checks (admin only)
- [ ] Add API tests
- [ ] Test: CRUD operations work

**2.2.5 Term API (REST) (3-4 hours)**
- [ ] Create REST API endpoints:
  - GET /api/v1/terms
  - GET /api/v1/terms/{id}
  - POST /api/v1/terms
  - PUT /api/v1/terms/{id}
  - DELETE /api/v1/terms/{id}
- [ ] Implement serializers
- [ ] Add permission checks (admin only)
- [ ] Add API tests
- [ ] Test: CRUD operations work

**2.2.6 Program UI (Admin) (5-6 hours)**
- [ ] Create program list view
- [ ] Create program detail view
- [ ] Create program create/edit form
- [ ] Implement validation
- [ ] Add accessibility features
- [ ] Test: Admins can manage programs

**2.2.7 Term UI (Admin) (4-5 hours)**
- [ ] Create term list view
- [ ] Create term detail view
- [ ] Create term create/edit form
- [ ] Implement validation
- [ ] Add accessibility features
- [ ] Test: Admins can manage terms

**2.2.8 Program-Term Association UI (3-4 hours)**
- [ ] Create program-term linking interface
- [ ] Implement association logic
- [ ] Add validation
- [ ] Test: Programs can be linked to terms

**Milestone 2.2 Deliverables:**
- Program CRUD operations
- Term CRUD operations
- Program-term relationships
- REST API endpoints
- Admin UI for program management
- All features tested and accessible

---

### Milestone 2.3: Course Management (6-8 weeks)

**Goal:** Full course lifecycle management

#### Tasks

**2.3.1 Course Model (4-5 hours)**
- [ ] Create Course model:
  - UUID
  - Name
  - Code (unique)
  - Description
  - Program (foreign key)
  - Term (foreign key)
  - Credits
  - Max enrollment
  - Status (draft/active/archived)
  - Created/updated timestamps
  - Created by (user UUID)
- [ ] Create database migration
- [ ] Add model tests
- [ ] Test: Course can be created

**2.3.2 Course Content Model (3-4 hours)**
- [ ] Create CourseContent model:
  - UUID
  - Course (foreign key)
  - Title
  - Content type (text/file/link)
  - Content
  - Order
  - Status (draft/published)
- [ ] Create database migration
- [ ] Add model tests
- [ ] Test: Content can be added to course

**2.3.3 Instructor Assignment (3-4 hours)**
- [ ] Create CourseInstructor model:
  - Course (foreign key)
  - User (foreign key, role=instructor)
  - Role (primary/assistant)
  - Assigned date
- [ ] Create database migration
- [ ] Add assignment tests
- [ ] Test: Instructors can be assigned

**2.3.4 Student Enrollment (4-5 hours)**
- [ ] Create Enrollment model:
  - UUID
  - Course (foreign key)
  - Student (foreign key, role=student)
  - Status (enrolled/dropped/completed)
  - Enrolled date
  - Completed date
- [ ] Create database migration
- [ ] Enforce max enrollment
- [ ] Add enrollment tests
- [ ] Test: Students can enroll

**2.3.5 Course API (REST) (5-6 hours)**
- [ ] Create REST API endpoints:
  - GET /api/v1/courses
  - GET /api/v1/courses/{id}
  - POST /api/v1/courses (admin only)
  - PUT /api/v1/courses/{id} (admin/instructor)
  - DELETE /api/v1/courses/{id} (admin only)
  - GET /api/v1/courses/{id}/students
  - POST /api/v1/courses/{id}/enroll
  - DELETE /api/v1/courses/{id}/drop
- [ ] Implement serializers
- [ ] Add permission checks
- [ ] Add API tests
- [ ] Test: All endpoints work correctly

**2.3.6 Course API (GraphQL) (5-6 hours)**
- [ ] Set up GraphQL schema
- [ ] Create Course type
- [ ] Create queries:
  - courses
  - course(id)
  - myCourses
- [ ] Create mutations:
  - createCourse
  - updateCourse
  - deleteCourse
  - enrollInCourse
  - dropCourse
- [ ] Add permission checks
- [ ] Add GraphQL tests
- [ ] Test: GraphQL API works

**2.3.7 Course UI (Admin) (6-7 hours)**
- [ ] Create course list view
- [ ] Create course detail view
- [ ] Create course create/edit form
- [ ] Implement validation
- [ ] Add instructor assignment UI
- [ ] Add accessibility features
- [ ] Test: Admins can manage courses

**2.3.8 Course UI (Instructor) (5-6 hours)**
- [ ] Create instructor course list
- [ ] Create course management view
- [ ] Create content management UI
- [ ] Create student roster view
- [ ] Add accessibility features
- [ ] Test: Instructors can manage their courses

**2.3.9 Course UI (Student) (5-6 hours)**
- [ ] Create course catalog view
- [ ] Create course detail view (student)
- [ ] Create enrollment UI
- [ ] Create my courses view
- [ ] Add accessibility features
- [ ] Test: Students can browse and enroll

**Milestone 2.3 Deliverables:**
- Course CRUD operations
- Instructor assignment
- Student enrollment
- Course content management
- REST and GraphQL APIs
- UI for all user roles
- All features tested and accessible

---

### Milestone 2.4: User Management (4-5 weeks)

**Goal:** Comprehensive user and permission management

#### Tasks

**2.4.1 User Profile (3-4 hours)**
- [ ] Extend User model:
  - First name
  - Last name
  - Phone
  - Address
  - Profile picture
  - Bio
- [ ] Create database migration
- [ ] Add profile tests
- [ ] Test: User profiles work

**2.4.2 Role Management (4-5 hours)**
- [ ] Create Role model:
  - Name
  - Description
  - Permissions
- [ ] Create UserRole model
- [ ] Implement role assignment
- [ ] Add role tests
- [ ] Test: Roles can be assigned

**2.4.3 Permission System (5-6 hours)**
- [ ] Define permissions:
  - program.create/read/update/delete
  - course.create/read/update/delete
  - user.create/read/update/delete
  - enrollment.create/read/update/delete
- [ ] Implement permission checking
- [ ] Add permission decorators
- [ ] Add permission tests
- [ ] Test: Permissions enforced

**2.4.4 Account Types (3-4 hours)**
- [ ] Implement account type logic:
  - Standard accounts
  - Service accounts (API only)
  - Test accounts (marked in UI)
- [ ] Add account type validation
- [ ] Add account type tests
- [ ] Test: Account types work correctly

**2.4.5 User Directory (4-5 hours)**
- [ ] Create user list view (admin)
- [ ] Implement search/filter
- [ ] Add user detail view
- [ ] Implement FERPA-compliant access:
  - Admins see all
  - Instructors see enrolled students
  - Students see limited info
- [ ] Add accessibility features
- [ ] Test: Directory works with proper access control

**2.4.6 User Management UI (5-6 hours)**
- [ ] Create user create/edit form (admin)
- [ ] Implement role assignment UI
- [ ] Implement permission management UI
- [ ] Add account type selection
- [ ] Add accessibility features
- [ ] Test: Admins can manage users

**2.4.7 FERPA Compliance (4-5 hours)**
- [ ] Implement data access controls:
  - Student data visible only to authorized users
  - Audit all access to student data
  - Implement consent management
- [ ] Add FERPA tests
- [ ] Document FERPA compliance
- [ ] Test: FERPA requirements met

**Milestone 2.4 Deliverables:**
- User profiles
- Role and permission system
- Account types implemented
- User directory with FERPA compliance
- User management UI
- All features tested

---

## Testing Strategy

### Unit Tests
- All models
- All services
- All serializers
- All validators

### Integration Tests
- Program creation flow
- Course creation flow
- Enrollment flow
- Permission enforcement
- Portal access control

### API Tests
- All REST endpoints
- All GraphQL queries/mutations
- Permission checks
- Error handling

### Accessibility Tests
- Keyboard navigation
- Screen reader compatibility
- Color contrast
- Focus indicators
- ARIA attributes

### FERPA Compliance Tests
- Data access controls
- Audit logging
- Consent management

### Coverage Target
- Overall: 80%+
- Security code: 100%
- FERPA code: 100%

## Documentation Requirements

### API Documentation
- [ ] OpenAPI/Swagger for REST API
- [ ] GraphQL schema documentation
- [ ] Authentication guide
- [ ] Error codes reference

### User Documentation
- [ ] Admin guide
- [ ] Instructor guide
- [ ] Student guide
- [ ] FAQ

### Compliance Documentation
- [ ] FERPA compliance report
- [ ] WCAG 2.2 AA compliance report
- [ ] Security controls documentation

## Deployment Plan

### Staging Deployment
1. Deploy each milestone incrementally
2. Run smoke tests
3. Verify accessibility
4. Test with real users (internal)
5. Gather feedback

### Feature Flags
- Use feature flags for:
  - New portals
  - GraphQL API
  - New UI features
- Enable gradually
- Monitor metrics

## Risk Management

### High Risks
- **FERPA non-compliance** - Mitigation: Regular compliance reviews, legal consultation
- **Accessibility issues** - Mitigation: Accessibility-first development, regular audits
- **Performance degradation** - Mitigation: Load testing, query optimization

### Medium Risks
- **Complex permissions** - Mitigation: Clear documentation, comprehensive testing
- **UI/UX issues** - Mitigation: User testing, iterative improvements

## Success Metrics

### Functional
- All CRUD operations work
- All user roles can perform their tasks
- Enrollment process smooth
- APIs functional

### Compliance
- FERPA compliance verified
- WCAG 2.2 AA compliance verified
- All audit logs complete

### Quality
- 80%+ test coverage
- All tests passing
- API documentation complete
- User documentation complete

### Performance
- API response time <200ms (p95)
- Page load time <2s (p95)
- Database queries <100ms (p95)

## Next Steps

After Phase 2 completion:
1. User acceptance testing
2. Performance optimization
3. Security review
4. Compliance audit
5. Phase 3 planning
6. Take 1-2 week break

## Notes

- Focus on FERPA compliance throughout
- Accessibility is not optional
- Test with real users early
- Document as you build
- Celebrate milestone completions!
